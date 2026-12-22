import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent
OLD = "archive/process-v5"


def load_spiral():
    spec = importlib.util.spec_from_file_location("spiral", SRC / "tools" / "spiral.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(ws, *args, env=None, ok=True):
    r = subprocess.run([sys.executable, "-I", str(ws / "tools" / "spiral.py"), *args], cwd=ws, capture_output=True, text=True,
                       env={**os.environ, **(env or {})})
    if ok and r.returncode:
        raise AssertionError(f"{args} failed: {r.stdout}{r.stderr}")
    return r


def setline(path, label, value):
    t = path.read_text()
    new, n = re.subn(rf"^(- {re.escape(label)}[^:\n]*:).*$", lambda m: f"{m.group(1)} {value}", t, count=1, flags=re.M)
    assert n, (path, label)
    path.write_text(new)


def fill(path, old, new):
    t = path.read_text()
    assert old in t, (path, old)
    path.write_text(t.replace(old, new, 1))


def add_rows(path, header, *rows):
    """Append rows to the table whose header line starts with header."""
    lines = path.read_text().split("\n")
    i = next(n for n, line in enumerate(lines) if line.startswith(header))
    j = i + 2
    while j < len(lines) and lines[j].startswith("|"):
        j += 1
    lines[j:j] = ["| " + " | ".join(r) + " |" for r in rows]
    path.write_text("\n".join(lines))


def first(folder):
    """The one item in a folder, skipping .keep and other dotfiles."""
    return next(x for x in sorted(folder.iterdir()) if not x.name.startswith("."))


def git_in(path, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=path, check=True, capture_output=True)


class TableRows(unittest.TestCase):
    TP = "| ID | Level | Then | Status (red / green) |\n|----|-------|------|----------------------|\n"
    EL = "### Effort log (units)\n| Run | Role | Effort | Units |\n|-----|------|--------|-------|\n"

    def test_header_heading_keeps_first_row(self):
        s = load_spiral()
        one = self.TP + "| BR-A1 | acceptance | ok | red |\n"
        self.assertEqual(s.table_rows(one, "| ID | Level"), [["BR-A1", "acceptance", "ok", "red"]])
        two = one + "| BR-A2 | unit | ok | green |\n"
        self.assertEqual([r[0] for r in s.table_rows(two, "| ID | Level")], ["BR-A1", "BR-A2"])
        self.assertEqual(s.table_rows(self.TP, "| ID | Level"), [])

    def test_heading_above_table_keeps_first_row(self):
        s = load_spiral()
        one = self.EL + "| 1 | build | high | 3 |\n"
        self.assertEqual(s.table_rows(one, "### Effort log"), [["1", "build", "high", "3"]])
        two = one + "| 2 | review | low | 1 |\n\n- Total units:\n"
        self.assertEqual([r[0] for r in s.table_rows(two, "### Effort log")], ["1", "2"])
        self.assertEqual(s.effort_total(two), 4)


class TimeZone(unittest.TestCase):
    def test_today_falls_back_to_utc_plus_7_without_tz_data(self):
        import datetime
        import zoneinfo
        from unittest import mock

        def missing(key):
            raise zoneinfo.ZoneInfoNotFoundError(f"No time zone found with key {key}")

        with mock.patch.object(zoneinfo, "ZoneInfo", missing):
            s = load_spiral()
        utc7 = datetime.timezone(datetime.timedelta(hours=7))
        self.assertEqual(s.TZ.utcoffset(None), datetime.timedelta(hours=7))
        self.assertEqual(s.TODAY, datetime.datetime.now(utc7).date().isoformat())


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.ws = self.tmp / "spiral"
        shutil.copytree(SRC, self.ws, ignore=shutil.ignore_patterns("archive", "products", "__pycache__", ".git", ".scratch"))
        for old in (SRC / "archive").iterdir() if (SRC / "archive").exists() else []:
            (self.ws / "archive" / old.name).mkdir(parents=True)
        shutil.copytree(SRC / OLD, self.ws / OLD, dirs_exist_ok=True)
        (self.ws / "products").mkdir()
        (self.ws / "products" / ".keep").write_text("")  # as in a fresh clone; no command may treat it as a product
        run(self.ws, "new-product", "customer-portal", "CP", "Khanh")
        self.p = self.ws / "products" / "customer-portal"

    def tearDown(self):
        def writable(func, path, *_):
            os.chmod(path, 0o700)
            func(path)
        shutil.rmtree(self.tmp, **({"onexc": writable} if sys.version_info >= (3, 12) else {"onerror": writable}))

    # Items from 5.2.0 can no longer be created; these helpers make them as the 5.2.0 commands did, from the archived templates.
    def old_cycle(self, name="export-csv", n=1):
        d = self.p / "cycles" / f"2026-12-20-CP-C{n:03d}-{name}"
        shutil.copytree(self.ws / OLD / "templates" / "cycle", d)
        (d / "README.md").unlink()
        for f in d.glob("*.md"):
            f.write_text(f.read_text().replace("Cycle NN: <name>", f"CP-C{n:03d}: {name}").replace("Cycle NN <name>", f"CP-C{n:03d} {name}"))
        return d

    def old_fast_lane(self, name="fix-total", n=1):
        f = self.p / "fast-lane" / f"2026-12-20-CP-{n:03d}-{name}.md"
        f.parent.mkdir(exist_ok=True)
        f.write_text((self.ws / OLD / "templates" / "fast-lane.md").read_text().replace("<short title>", f"CP-{n:03d} {name}"))
        return f

    def old_intake(self, name="bulk-tags", n=1):
        f = self.p / "intake" / f"2026-12-20-CP-IN-{n:03d}-{name}.md"
        f.parent.mkdir(exist_ok=True)
        f.write_text((self.ws / OLD / "templates" / "intake.md").read_text().replace("<short title>", f"CP-IN-{n:03d} {name}"))
        return f


CP1252_DEFAULT = """import pathlib, runpy, sys
read, write = pathlib.Path.read_text, pathlib.Path.write_text
pathlib.Path.read_text = lambda self, encoding=None, **k: read(self, encoding=encoding or "cp1252", **k)
pathlib.Path.write_text = lambda self, data, encoding=None, **k: write(self, data, encoding=encoding or "cp1252", **k)
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""


class Utf8Files(Base):
    def test_non_ascii_text_survives_a_cp1252_default(self):
        owner = "Nguyễn Văn Đức"
        for args in (("new-product", "da-nang", "DN", owner), ("new-item", "da-nang", "first-item"), ("check",)):
            r = subprocess.run([sys.executable, "-I", "-c", CP1252_DEFAULT, str(self.ws / "tools" / "spiral.py"), *args],
                               cwd=self.ws, capture_output=True, encoding="utf-8", errors="replace")
            self.assertEqual(r.returncode, 0, f"{args}: {r.stdout}{r.stderr}")
        self.assertIn(f"- Owner: {owner}", (self.ws / "products" / "da-nang" / "overview.md").read_text(encoding="utf-8"))


class Workspace(Base):

    def test_nightly_defaults_time_and_says_so(self):
        r = run(self.ws, "new-nightly", "customer-portal")
        self.assertIn("at 04:00. Tell the user the run time", r.stdout)
        self.assertIn("default 04:00, product time zone): 04:00", (self.p / "nightly" / "nightly-audit.md").read_text())

    def test_duplicate_code_refused(self):
        r = run(self.ws, "new-product", "other", "CP", "Khanh", ok=False)
        self.assertNotEqual(r.returncode, 0)

    def test_old_lane_commands_are_gone(self):
        for cmd in ("new-intake", "new-cycle", "new-fast-lane", "new-simple", "escalate"):
            r = run(self.ws, cmd, "customer-portal", "x", ok=False)
            self.assertIn("Commands:", r.stdout, cmd)
        self.assertFalse(list(self.p.glob("*/*-x.md")))

    def test_board_shows_first_risk(self):
        sep = next(x for x in (self.p / "risk-register.md").read_text().splitlines() if x.startswith("|----"))
        fill(self.p / "risk-register.md", sep, sep + "\n| R1 | data loss | 3 | 5 | 15 | Khanh | backups | open | CP-001 | |")
        run(self.ws, "board")
        self.assertIn("R1 data loss (15)", (self.ws / "portfolio.md").read_text())

    def test_board_writes_forward_slash_paths(self):
        run(self.ws, "new-item", "customer-portal", "export-csv")
        run(self.ws, "new-incident", "customer-portal", "login-loop")
        run(self.ws, "board")
        backlog = (self.p / "backlog.md").read_text()
        self.assertIn("`products/customer-portal/items/", backlog)
        self.assertNotIn("\\", backlog)
        self.assertIn("CP-INC-001", (self.ws / "portfolio.md").read_text())
        self.assertIn("incident open", run(self.ws, "inbox").stdout)
        run(self.ws, "check")

    def test_check_flags_simple_lane_items_left_from_5x(self):
        (self.p / "simple").mkdir()
        (self.p / "simple" / ".keep").write_text("")
        run(self.ws, "check")
        (self.p / "simple" / "2026-12-20-CP-001-tags.md").write_text("# Simple lane: CP-001 tags\n\n- Stage: build\n")
        r = run(self.ws, "check", ok=False)
        self.assertIn("products/customer-portal/simple/", r.stdout)
        self.assertIn("finish them on 5.2.0 or open a new item from each", r.stdout)

    def test_check_resolves_archived_paths_only_outside_the_live_process(self):
        (self.ws / "shared" / "note.md").write_text("Old steps: `process/simple-lane.md`.\n")
        run(self.ws, "check")
        (self.ws / "process" / "note.md").write_text("See `process/simple-lane.md`.\n")
        self.assertIn("process/note.md:1: missing process/simple-lane.md", run(self.ws, "check", ok=False).stdout)

    def test_process_eval_scoring(self):
        cases = json.loads((self.ws / "shared/process-evals/cases.json").read_text())
        good = self.tmp / "good.json"
        good.write_text(json.dumps({c["id"]: c["expect"] for c in cases}))
        run(self.ws, "process-eval", "score", str(good))
        bad = self.tmp / "bad.json"
        bad.write_text(json.dumps({c["id"]: {"route": "build"} for c in cases}))
        self.assertNotEqual(run(self.ws, "process-eval", "score", str(bad), ok=False).returncode, 0)

    def test_process_eval_entry_undo_and_hard_keys(self):
        cases = {c["id"]: c for c in json.loads((self.ws / "shared/process-evals/cases.json").read_text())}
        self.assertEqual(cases["PE-09"]["expect"], {"product": "customer-portal", "route": "design", "entry": "prototype"})
        self.assertEqual(cases["PE-17"]["expect"]["entry"], "prototype")
        for i in ("PE-03", "PE-06", "PE-19"):
            self.assertEqual(cases[i]["expect"]["entry"], "item")
        for i in ("PE-02", "PE-06", "PE-07", "PE-18", "PE-24"):
            self.assertEqual(cases[i]["expect"]["undo"], "no", i)
            self.assertIn("undo", cases[i].get("hard_keys", []) + (["undo"] if cases[i]["hard"] else []), i)
        self.assertFalse(cases["PE-06"]["hard"])
        self.assertEqual(sorted(cases["PE-06"]["hard_keys"]), ["entry", "undo"])
        routes = {c["expect"].get("route") for c in cases.values()}
        self.assertFalse(routes & {"fast-lane", "simple", "full-cycle"})
        good = {i: dict(c["expect"]) for i, c in cases.items()}
        good["PE-06"]["undo"] = "yes"
        f = self.tmp / "undo.json"
        f.write_text(json.dumps(good))
        self.assertIn("Hard cases missed: PE-06", run(self.ws, "process-eval", "score", str(f), ok=False).stdout)
        good["PE-06"]["undo"] = "no"
        good["PE-06"]["route"] = "build"
        f.write_text(json.dumps(good))
        run(self.ws, "process-eval", "score", str(f))


class OldCycles(Base):
    """Cycles from 5.2.0 finish on the old rules; only stop is new."""

    def test_cycle_stages_need_proof(self):
        d = self.old_cycle()
        r = run(self.ws, "advance", "customer-portal", "CP-C001", ok=False)
        self.assertIn("Reviewed and approved", r.stdout)
        self.assertIn(f"{OLD}/process/4-plan.md", r.stdout)
        fill(d / "test-plan.md", "- [ ] Reviewed and approved", "- [x] Reviewed and approved")
        out = run(self.ws, "advance", "customer-portal", "CP-C001").stdout
        self.assertIn("plan -> risk", out)
        self.assertIn(f"{OLD}/process/5-risk-prototype.md", out)
        self.assertNotEqual(run(self.ws, "advance", "customer-portal", "CP-C001", ok=False).returncode, 0)
        fill(d / "cycle.md", "- Review decision: go ahead / change the plan / drop", "- Review decision: go ahead")
        run(self.ws, "advance", "customer-portal", "CP-C001")
        r = run(self.ws, "advance", "customer-portal", "CP-C001", ok=False)
        self.assertIn("no test cases", r.stdout)

    def test_build_gate_reads_rows_after_a_blank_line(self):
        d = self.old_cycle()
        fill(d / "cycle.md", "- Stage: plan", "- Stage: build")
        sep = "|----|-------|-----------------------------------|-------|------|------|----------------------|"
        fill(d / "test-plan.md", sep, sep + "\n| CP-1 | unit | a | b | c | d | green |\n\n| CP-2 | unit | a | b | c | d | red |")
        self.assertIn("CP-2", run(self.ws, "advance", "customer-portal", "CP-C001", ok=False).stdout)

    def test_build_gate_passes_only_green_statuses(self):
        d = self.old_cycle()
        fill(d / "cycle.md", "- Stage: plan", "- Stage: build")
        sep = "|----|-------|-----------------------------------|-------|------|------|----------------------|"
        fill(d / "test-plan.md", sep, sep + "\n| CP-1 | unit | a | b | c | d | green, restored |\n| CP-2 | unit | a | b | c | d | not run |"
                                            "\n| CP-3 | unit | a | b | c | d | |\n| CP-4 | unit | a | b | c | d | covered by CP-1, green |\n| CP-5 | unit | a | b | c | d | red |")
        r = run(self.ws, "advance", "customer-portal", "CP-C001", ok=False)
        self.assertIn("still red: CP-5", r.stdout)
        self.assertIn("not green: CP-2 (not run), CP-3 (empty), CP-4 (covered by CP-1, green)", r.stdout)
        self.assertNotIn("CP-1 (", r.stdout)
        for old, new in (("| not run |", "| green |"), ("| d | |", "| d | Green |"), ("| covered by CP-1, green |", "| green |"), ("| d | red |", "| d | green |")):
            fill(d / "test-plan.md", old, new)
        self.assertIn("build -> verify", run(self.ws, "advance", "customer-portal", "CP-C001").stdout)

    def test_gate_needs_signature_and_shows_in_inbox(self):
        d = self.old_cycle()
        fill(d / "cycle.md", "- Stage: plan", "- Stage: gate")
        fill(d / "eval-report.md", "- Result: pass / pass with conditions / fail", "- Result: pass")
        self.assertIn("sign the eval gate", run(self.ws, "inbox").stdout)
        self.assertIn("Signed off by", run(self.ws, "advance", "customer-portal", "CP-C001", ok=False).stdout)
        fill(d / "eval-report.md", "- Signed off by (a person):", "- Signed off by (a person): Khanh")
        self.assertIn("gate -> release", run(self.ws, "advance", "customer-portal", "CP-C001").stdout)

    def test_release_gate_needs_rollback_flag_and_final_go(self):
        d = self.old_cycle()
        rel = d / "release.md"
        fill(d / "cycle.md", "- Stage: plan", "- Stage: release")
        fill(rel, "- Released to everyone / rolled back (incident ID):", "- Released to everyone / rolled back (incident ID): yes")
        r = run(self.ws, "advance", "customer-portal", "CP-C001", ok=False)
        for need in ("Rollback tried", "Flag or rollout method", "4 Everyone"):
            self.assertIn(need, r.stdout)
        fill(rel, "- Flag or rollout method:", "- Flag or rollout method: none")
        fill(rel, "- Rollback tried outside production (date, result):", "- Rollback tried outside production (date, result): 2026-12-19, ok")
        fill(rel, "| 4 Everyone | | |", "| 4 Everyone | 2026-12-20 | Khanh |")
        self.assertIn("release -> review", run(self.ws, "advance", "customer-portal", "CP-C001").stdout)

    def test_board_and_budget(self):
        fill(self.p / "overview.md", "- Effort budget per item", "- Effort budget per cycle (effort units): 5\n- Effort budget per item")
        d = self.old_cycle()
        sep = "|-----|------|-------|-------|--------|-------|"
        fill(d / "cycle.md", sep, sep + "\n| 1 | build | Claude | Opus 5.5 | high | 3 |\n| 2 | build | Claude | Opus 5.5 | high | 3 |")
        self.assertIn("(6 of 5 units)", run(self.ws, "inbox").stdout)
        fill(d / "cycle.md", "- Effort budget for this cycle (units, from overview.md):", "- Effort budget for this cycle (units, from overview.md): 8")
        self.assertNotIn("effort budget", run(self.ws, "inbox").stdout)
        run(self.ws, "board")
        self.assertIn("CP-C001 plan", (self.ws / "portfolio.md").read_text())
        self.assertIn("| 6 / 8 |", (self.ws / "portfolio.md").read_text())
        fill(d / "cycle.md", "| high | 3 |", "| high | 5 |")
        self.assertIn("effort log row '1'", run(self.ws, "check", ok=False).stdout)

    def test_stop_a_cycle_before_release(self):
        d = self.old_cycle()
        fill(d / "cycle.md", "- Stage: plan", "- Stage: build")
        self.assertIn("who and why", run(self.ws, "stop", "customer-portal", "CP-C001", "Khanh", ok=False).stdout)
        out = run(self.ws, "stop", "customer-portal", "CP-C001", "Khanh", "the", "prize", "model", "changed").stdout
        self.assertIn("build -> stopped", out)
        t = (d / "cycle.md").read_text()
        self.assertIn("- Stage: stopped", t)
        self.assertRegex(t, r"- Stopped by: Khanh, \d{4}-\d\d-\d\d\n- Stopped because: the prize model changed")
        run(self.ws, "check")
        run(self.ws, "board")
        self.assertNotIn("CP-C001", (self.p / "backlog.md").read_text())
        self.assertIn("| customer-portal (CP) | Khanh | none |", (self.ws / "portfolio.md").read_text())
        self.assertIn("already stopped", run(self.ws, "advance", "customer-portal", "CP-C001", ok=False).stdout)
        d2 = self.old_cycle("other", 2)
        fill(d2 / "cycle.md", "- Stage: plan", "- Stage: release")
        self.assertIn("rollback", run(self.ws, "stop", "customer-portal", "CP-C002", "Khanh", "late", ok=False).stdout)


class OldFastLaneAndIntake(Base):
    def test_check_flags_any_file_left_in_a_simple_folder(self):
        log = self.p / "simple" / "CP-022-proof" / "run.log"
        log.parent.mkdir(parents=True)
        log.write_text("x")
        self.assertIn("simple", run(self.ws, "check", ok=False).stdout)

    def item(self, kind):
        f = self.old_fast_lane()
        fill(f, "- Type: bug fix / clarify requirement / small task / wording", f"- Type: {kind}")
        fill(f, "- [ ] Estimate is 3 points or less", "- [x] Estimate is 3 points or less")
        return f

    def advance(self, ok=True):
        return run(self.ws, "advance", "customer-portal", "CP-001", ok=ok).stdout

    def test_bug_fix_needs_failing_test_and_proof(self):
        f = self.item("bug fix")
        out = self.advance(ok=False)
        for need in ("stays at build", "Failing test added", "Test passes", "Bug no longer reproduces", f"{OLD}/process/fast-lane.md"):
            self.assertIn(need, out)
        fill(f, "- Failing test added (link):", "- Failing test added (link): https://example.test/pr/1")
        fill(f, "- [ ] Test passes", "- [x] Test passes")
        fill(f, "- [ ] Bug no longer reproduces", "- [x] Bug no longer reproduces")
        self.assertIn("build -> review", self.advance())
        self.assertIn("One person reviewed the change", self.advance(ok=False))
        self.assertIn("approve and merge", run(self.ws, "inbox").stdout)
        fill(f, "- [ ] One person reviewed the change", "- [x] One person reviewed the change")
        self.assertIn("review -> done", self.advance())

    def test_wording_needs_draft_then_person(self):
        f = self.item("wording")
        self.assertIn("Draft", self.advance(ok=False))
        fill(f, "- Draft (by agent):", "- Draft (by agent): new button label")
        self.assertIn("build -> review", self.advance())
        fill(f, "- [ ] Person approved", "- [x] Person approved")
        fill(f, "- [ ] Unslop lint passes", "- [x] Unslop lint passes")
        self.assertIn("review -> done", self.advance())

    def test_intake_reads_as_before_until_an_item_names_it(self):
        f = self.old_intake()
        fill(f, "- Final score:", "- Final score: 2")
        self.assertIn("CP-IN-001: a 5.x intake: it goes on as an item", run(self.ws, "inbox").stdout)
        r = run(self.ws, "advance", "customer-portal", "CP-IN-001", ok=False)
        self.assertIn("new-item", r.stdout)
        run(self.ws, "board")
        self.assertIn("| CP-IN-001 | intake | open |", (self.p / "backlog.md").read_text())
        run(self.ws, "new-item", "customer-portal", "bulk-tags")
        item = first(self.p / "items")
        self.assertIn("CP-001", item.name)
        setline(item, "From", "Lan, support chat; intake CP-IN-001")
        run(self.ws, "board")
        self.assertNotIn("CP-IN-001", (self.p / "backlog.md").read_text())
        self.assertNotIn("CP-IN-001", run(self.ws, "inbox").stdout)


ACCEPT = """import os, pathlib, sys
c = os.environ["SPIRAL_CRITERION"]
runs = pathlib.Path(os.environ["SPIRAL_PROOF_DIR"]) / f".{c}.runs"
n = int(runs.read_text()) + 1 if runs.exists() else 1
runs.write_text(str(n))
spec = open("fail.txt").read().split()
fail = c in spec or (f"{c}@2" in spec and n % 2 == 0)
print("criterion", c, "commit", os.environ["SPIRAL_COMMIT"], "run", n)
if c == "AC1" and not fail:
    open(os.environ["SPIRAL_PROOF_FILE"], "wb").write(b"" if "emptypng" in spec else b"\\x89PNG\\r\\n\\x1a\\n")
if "dirty" in spec:
    open("tests/test_tags.py", "a").write("# touched by a run\\n")
sys.exit(1 if fail else 0)
"""

Q, CRIT, VAL = "| Owner question", "| ID | Criterion", "| Value | Where"
CHAL, SLICE, REV, FIND = "| Challenge round", "| Slice |", "| Reviewer (agent", "| ID | Finding"


class ItemHelpers:
    def item(self, name="bulk-tags", points=None, undo=False):
        run(self.ws, "new-item", "customer-portal", name, *([str(points)] if points else []), *(["can-undo"] if undo else []))
        return sorted((self.p / "items").glob(f"*-{name}.md"))[-1]

    def design(self, f, points=5, undo="yes", schema="no", model="no", challenge=0):
        setline(f, "Points", points)
        setline(f, "Can be undone", undo)
        setline(f, "Schema changes", schema)
        setline(f, "Output comes from a model", model)
        setline(f, "Designed by", "Claude, Opus 5.5")
        setline(f, "Studied first", "tags.ts save path and 20 real order rows")
        setline(f, "Reference to compare with", "the live order list on a phone")
        setline(f, "Request", "Let support staff tag orders in bulk.")
        setline(f, "Sharpened request", "Support staff tag up to 50 orders at once.")
        setline(f, "Summary posted to the owner", "team chat, 2026-12-22 10:00")
        add_rows(f, CRIT, ["AC1", "Given a list, When the user tags rows, Then the tags show", "screenshot", "", "", ""],
                 ["AC2", "Given tags, When the API is called, Then it returns them", "output", "", "", ""])
        add_rows(f, VAL, ["orders tagged per day", "admin report", "at least 1", "", ""])
        for n in range(1, challenge + 1):
            add_rows(f, CHAL, [str(n), "Codex, gpt-6.3-astra", f"finding {n}", f"change {n}"])

    def tree(self, f):
        """The product repo: main with the acceptance test, then the item's branch, where checkout would put it."""
        name = f.stem.split("-", 5)[5]
        t = self.tmp / "worktrees" / "customer-portal" / f"{f.stem.split('-')[3]}-{f.stem.split('-')[4]}-{name}"
        t.mkdir(parents=True)
        (t / "accept.py").write_text(ACCEPT)
        (t / "fail.txt").write_text("")
        (t / "tests").mkdir()
        (t / "tests" / "test_tags.py").write_text("def test_tags():\n    assert True\n")
        git_in(t, "init", "-q", "-b", "main")
        git_in(t, "add", ".")
        git_in(t, "commit", "-q", "-m", "first")
        git_in(t, "checkout", "-q", "-b", f"feat/CP-001-{name}")
        setline(self.p / "overview.md", "Acceptance test command", f'"{sys.executable}" -I accept.py')
        return t

    def commit(self, t, fail="", files=None):
        (t / "fail.txt").write_text(fail)
        for path, text in (files or {}).items():
            (t / path).write_text(text)
        git_in(t, "add", ".")
        git_in(t, "commit", "-q", "--allow-empty", "-m", "change")
        return self.head(t)

    def head(self, t):
        return subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], cwd=t, capture_output=True, text=True).stdout.strip()

    def built(self, f, t, rounds="1"):
        """Everything build needs except prove and the review."""
        setline(f, "Builder", "Claude, Opus 5.5, xhigh")
        setline(f, "Rough version shown to the owner", "screenshot in team chat, 2026-12-22 11:00")
        setline(f, "Rollback tried", "2026-12-22, revert on staging, old list came back")
        add_rows(f, SLICE, ["1", "end to end: tag one row and see it", "pass", "AC1 log"])
        setline(f, "Round", rounds)

    def review(self, f, commit, reviewers=(("Codex, gpt-6.3-astra", "yes"),), findings=()):
        setline(f, "Commit reviewed", commit)
        setline(f, "Given to the reviewer", "request, criteria, reference and commit, in a new session")
        setline(f, "Tried and compared", "tagged 3 rows, wrong input, back, refresh; compared full size and cropped with the live list")
        add_rows(f, REV, *[list(r) for r in reviewers])
        if findings:
            add_rows(f, FIND, *[list(r) for r in findings])

    def ready_to_ship(self, f, points=5, undo="yes"):
        self.design(f, points=points, undo=undo, challenge=2 if points >= 8 or undo == "no" else 0)
        run(self.ws, "advance", "customer-portal", self.id(f))
        t = self.tree(f)
        sha = self.commit(t)
        run(self.ws, "prove", "customer-portal", self.id(f))
        self.built(f, t)
        panel = (("Codex, gpt-6.3-astra", undo), ("Claude, Fable 5.2", undo), ("Claude, Opus 5.5", undo))
        self.review(f, sha, reviewers=panel if points >= 8 or undo == "no" else panel[:1])
        out = run(self.ws, "advance", "customer-portal", self.id(f)).stdout
        self.assertIn("build -> ship", out)
        return t

    def id(self, f):
        return re.search(r"CP-\d+", f.name).group()

    def deploy(self, row, commit, values="1 order tagged in the admin report", result="ok"):
        d = self.p / "deploys.md"
        t = d.read_text()
        t = re.sub(rf"^(\| {row} \|(?:[^|]*\|){{5}}).*$", lambda m: m.group(1) + f" {commit} | {values} | {result} |", t, count=1, flags=re.M)
        d.write_text(t)

    def built_item(self, name="bulk-tags", points=5, undo="yes", schema="no", model="no", files=None):
        f = self.item(name)
        self.design(f, points=points, undo=undo, schema=schema, model=model, challenge=2 if points >= 8 or undo == "no" else 0)
        if model == "yes":
            setline(f, "Evals", "v3, 40 of 40 pass")
        if schema == "yes":
            setline(f, "Old version wrote and no new data was lost", "2026-12-22, v1 wrote 3 rows, all new fields kept")
        run(self.ws, "advance", "customer-portal", self.id(f))
        t = self.tree(f)
        sha = self.commit(t, files=files)
        run(self.ws, "prove", "customer-portal", self.id(f), ok=False)
        self.built(f, t)
        panel = (("Codex, gpt-6.3-astra", undo), ("Claude, Fable 5.2", undo), ("Claude, Opus 5.5", undo))
        self.review(f, sha, reviewers=panel if points >= 8 or undo == "no" else panel[:1])
        return f, t, sha

    def refused(self, need, item="CP-001"):
        r = run(self.ws, "advance", "customer-portal", item, ok=False)
        self.assertNotEqual(r.returncode, 0, need)
        self.assertIn(need, r.stdout)

    def shipped(self, f, t, row="D1"):
        self.deploy(row, self.head(t))
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 | yes |")
        setline(f, "Actual points", "5")
        setline(f, "Lesson", "none")

    def merge_rules(self, agents="yes", deploys="no"):
        setline(self.p / "overview.md", "Agents merge", agents)
        setline(self.p / "overview.md", "Merging deploys by itself", deploys)


class Item(ItemHelpers, Base):
    def test_new_item_starts_at_design_or_at_build_at_3_points_or_less(self):
        f = self.item()
        self.assertRegex(f.name, r"^\d{4}-\d\d-\d\d-CP-001-bulk-tags\.md$")
        t = f.read_text()
        for line in ("- Stage: design", "- Owner: Khanh", "- Check-ins (at the end, or along the way when the requester asks): at the end"):
            self.assertIn(line, t)
        small = self.item("fix-total", points=2, undo=True)
        self.assertIn("CP-002", small.name)
        self.assertIn("- Stage: build", small.read_text())
        self.assertRegex(small.read_text(), r"- Points \([^)]*\): 2\n")
        self.assertRegex(small.read_text(), r"- Can be undone \([^)]*\): yes\n")
        self.assertIn("- Stage: design", self.item("refund-cap", points=2).read_text())
        self.assertIn("- Stage: design", self.item("five", points=5, undo=True).read_text())
        self.assertIn("can-undo", run(self.ws, "new-item", "customer-portal", "odd", "2", "maybe", ok=False).stdout)
        self.assertIn("- Stage: design", self.item("bigger", points=8).read_text())
        r = run(self.ws, "new-item", "customer-portal", "huge", "21", ok=False)
        self.assertIn("split", r.stdout)
        self.assertIn("1, 2, 3, 5, 8 or 13", run(self.ws, "new-item", "customer-portal", "odd", "4", ok=False).stdout)
        run(self.ws, "check")
        run(self.ws, "board")
        self.assertIn("| CP-001 | item | design |", (self.p / "backlog.md").read_text())

    def test_design_exit_needs_answers_criteria_values_marks_and_study(self):
        f = self.item()
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        for need in ("stays at design", "Points", "Can be undone", "Schema changes", "Output comes from a model", "Studied first",
                     "Reference to compare with", "acceptance criteria", "expected real value", "Summary posted"):
            self.assertIn(need, r)
        self.design(f)
        add_rows(f, Q, ["Should staff see other venues' tags?", ""])
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("open owner question: Should staff see other venues' tags?", r)
        self.assertIn("answer the open questions", run(self.ws, "inbox").stdout)
        fill(f, "venues' tags? |  |", "venues' tags? | no, own venue only |")
        fill(f, "Then it returns them", "it returns them")
        self.assertIn("AC2: Given / When / Then", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)
        fill(f, "it returns them", "Then it returns them")
        setline(f, "Check-ins", "now and then")
        self.assertIn("Check-ins", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)
        setline(f, "Check-ins", "along the way")
        self.assertIn("design -> build", run(self.ws, "advance", "customer-portal", "CP-001").stdout)

    def test_points_21_is_split_first(self):
        f = self.item()
        self.design(f, points=21)
        self.assertIn("split", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)

    def test_challenge_from_another_vendor_in_two_rounds_at_8_points_or_when_it_cannot_be_undone(self):
        for points, undo, name in ((8, "yes", "eight"), (5, "no", "money")):
            f = self.item(name)
            self.design(f, points=points, undo=undo)
            add_rows(f, CHAL, ["1", "Claude, Fable 5.2", "too broad", "narrowed"])
            r = run(self.ws, "advance", "customer-portal", self.id(f), ok=False).stdout
            self.assertIn("challenge", r)
            self.assertIn("another vendor", r)
            add_rows(f, CHAL, ["2", "Codex, gpt-6.3-astra", "fine now", "none"])
            self.assertIn("2 rounds", run(self.ws, "advance", "customer-portal", self.id(f), ok=False).stdout)
            add_rows(f, CHAL, ["3", "Codex, gpt-6.3-astra", "still fine", "none"])
            self.assertIn("design -> build", run(self.ws, "advance", "customer-portal", self.id(f)).stdout)

    def test_prove_needs_two_passes_in_a_row_and_three_for_model_output(self):
        f = self.item()
        self.design(f)
        run(self.ws, "advance", "customer-portal", "CP-001")
        t = self.tree(f)
        self.commit(t, fail="AC2@2")
        out = run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("AC1 pass", out)
        self.assertIn("AC2 fail", out)
        self.assertEqual((f.parent / "CP-001-proof" / ".AC1.runs").read_text(), "2")
        self.assertTrue((f.parent / "CP-001-proof" / "AC1.png").exists())
        sha = self.commit(t)
        self.assertIn("AC2 pass", run(self.ws, "prove", "customer-portal", "CP-001").stdout)
        text = f.read_text()
        self.assertIn(f"| AC2 | Given tags, When the API is called, Then it returns them | output | CP-001-proof/AC2.log | pass | {sha} |", text)
        self.assertIn(f"| {sha} | AC2 | pass |", text)
        self.assertIn(sha, (f.parent / "CP-001-proof" / "AC2.log").read_text())
        setline(f, "Output comes from a model", "yes")
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.assertEqual((f.parent / "CP-001-proof" / ".AC1.runs").read_text(), "7")
        (t / "dirty.txt").write_text("x")
        self.assertIn("uncommitted", run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout)

    def test_prove_scans_for_secrets_and_lists_changed_tests(self):
        f = self.item()
        self.design(f)
        run(self.ws, "advance", "customer-portal", "CP-001")
        t = self.tree(f)
        key = "AKIA" + "QWERTYUIOPASDFGH"
        self.commit(t, files={"config.py": f'KEY = "{key}"\n', "tests/test_tags.py": "def test_tags():\n    assert 1\n", "tests/test_new.py": "x = 1\n"})
        run(self.ws, "prove", "customer-portal", "CP-001", ok=False)
        text = f.read_text()
        self.assertRegex(text, r"- Secret scan \(written by prove\): found 1 at [0-9a-f]{12}")
        log = (f.parent / "CP-001-proof" / "secret-scan.log").read_text()
        self.assertIn("config.py:1", log)
        self.assertNotIn(key, log + text)
        self.assertIn("| tests/test_tags.py |  |  |", text)
        self.assertNotIn("test_new.py", text)
        self.built(f, t)
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("Secret scan", r)
        self.assertIn("tests/test_tags.py: changed existing test needs its reason and the reviewer's yes", r)
        self.commit(t, files={"config.py": "KEY = None\n"})
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.assertRegex(f.read_text(), r"- Secret scan \(written by prove\): clean at [0-9a-f]{12}")
        fill(f, "| tests/test_tags.py |  |  |", "| tests/test_tags.py | assert style only | yes |")
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.assertIn("| tests/test_tags.py | assert style only | yes |", f.read_text())

    def test_build_exit_needs_grades_rollback_schema_and_evals(self):
        f = self.item()
        self.design(f, schema="yes", model="yes")
        run(self.ws, "advance", "customer-portal", "CP-001")
        t = self.tree(f)
        sha = self.commit(t)
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.review(f, sha)
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        for need in ("Builder", "Rough version shown", "Rollback tried", "slice", "Old version wrote", "Evals", "Round"):
            self.assertIn(need, r)
        self.built(f, t)
        add_rows(f, SLICE, ["2", "paging", "fail", "AC2 log"], ["3", "detail", "", ""])
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("slice 2: graded fail", r)
        self.assertIn("slice 3: no grade", r)
        fill(f, "| paging | fail |", "| paging | pass |")
        fill(f, "| detail |  |  |", "| detail | pass | AC1 log |")
        setline(f, "Old version wrote", "2026-12-22, old build wrote 3 rows, new columns kept")
        setline(f, "Evals", "v3, fail 81% of 90%")
        self.assertIn("Evals", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)
        setline(f, "Evals", "v3, pass 93% of 90%")
        self.assertIn("build -> ship", run(self.ws, "advance", "customer-portal", "CP-001").stdout)

    def test_review_other_vendor_panel_undo_view_and_separate_fix_pass(self):
        f = self.item()
        self.design(f, points=8, challenge=2)
        run(self.ws, "advance", "customer-portal", "CP-001")
        t = self.tree(f)
        old = self.commit(t)
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.built(f, t)
        self.review(f, old, reviewers=(("Claude, Fable 5.2", "yes"),))
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("other vendor", r)
        self.assertIn("panel", r)
        add_rows(f, REV, ["Codex, gpt-6.3-astra", "no"], ["Claude, Opus 5.5", "yes"])
        self.assertIn("a reviewer says it can't be undone", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)
        fill(f, "| Codex, gpt-6.3-astra | no |", "| Codex, gpt-6.3-astra | yes |")
        add_rows(f, FIND, ["F1", "missing null check", "tags.ts:4", "yes", old, old], ["F2", "name", "tags.ts:9", "no", old, ""],
                 ["F3", "race", "tags.ts:12", "", old, ""])
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("F1: fixed on the commit it was found on", r)
        self.assertIn("F3: blocking and not fixed", r)
        self.assertNotIn("F2", r)
        new = self.commit(t)
        self.assertIn("run prove again", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)
        run(self.ws, "prove", "customer-portal", "CP-001")
        fill(f, f"| yes | {old} | {old} |", f"| yes | {old} | {new} |")
        fill(f, f"|  | {old} |  |", f"| yes | {old} | {new} |")
        self.assertIn("commit reviewed", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)
        setline(f, "Commit reviewed", new)
        setline(f, "Round", "3")
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("past 2 rounds", r)
        self.assertIn("review went past 2 rounds", run(self.ws, "inbox").stdout)
        setline(f, "Owner's call after round 2", "Khanh: one more round, then ship")
        self.assertIn("build -> ship", run(self.ws, "advance", "customer-portal", "CP-001").stdout)

    def test_small_item_needs_the_design_checks_at_build_but_no_summary_or_rough_version(self):
        f = self.item("fix-total", points=2, undo=True)
        t = self.tree(f)
        sha = self.commit(t)
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("acceptance criteria", r)
        self.design(f, points=2)
        setline(f, "Summary posted to the owner", "")
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.built(f, t)
        setline(f, "Rough version shown to the owner", "")
        self.review(f, sha)
        self.assertIn("build -> ship", run(self.ws, "advance", "customer-portal", "CP-001").stdout)

    def test_small_item_that_cannot_be_undone_still_needs_the_challenge(self):
        f = self.item("refund-cap", points=2, undo=True)
        t = self.tree(f)
        sha = self.commit(t)
        self.design(f, points=2, undo="no")
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.built(f, t)
        self.review(f, sha, reviewers=(("Codex, gpt-6.3-astra", "no"), ("Claude, Fable 5.2", "no"), ("Claude, Opus 5.5", "no")))
        self.assertIn("challenge", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)

    def test_stop_an_item_at_design_or_build_only(self):
        f = self.item()
        self.assertIn("who and why", run(self.ws, "stop", "customer-portal", "CP-001", ok=False).stdout)
        self.assertIn("design -> stopped", run(self.ws, "stop", "customer-portal", "CP-001", "Khanh", "not", "needed").stdout)
        self.assertIn("- Stopped because: not needed", f.read_text())
        self.assertIn("already stopped", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)
        run(self.ws, "check")
        run(self.ws, "board")
        self.assertNotIn("CP-001", (self.p / "backlog.md").read_text())
        g = self.item("other")
        self.ready_to_ship(g)
        self.assertIn("at ship", run(self.ws, "stop", "customer-portal", "CP-002", "Khanh", "late", ok=False).stdout)


class Ship(ItemHelpers, Base):
    def test_inbox_names_items_that_cannot_be_undone_when_only_they_wait(self):
        self.ready_to_ship(self.item("refund-cap"), undo="no")
        self.assertIn("customer-portal: say go to deploy naming each, as they can't be undone: CP-001", run(self.ws, "inbox").stdout)

    def test_go_is_the_owners_per_product_and_names_items_that_cannot_be_undone(self):
        a = self.item("bulk-tags")
        ta = self.ready_to_ship(a)
        b = self.item("refund-cap")
        self.ready_to_ship(b, undo="no")
        inbox = run(self.ws, "inbox").stdout
        self.assertIn("customer-portal: say go to deploy CP-001; can't be undone, name each in the go: CP-002  (products/customer-portal/deploys.md)", inbox)
        self.assertEqual(inbox.count("say go"), 1)
        self.assertIn("product owner", run(self.ws, "go", "customer-portal", "Lan", ok=False).stdout)
        self.assertIn("CP-009", run(self.ws, "go", "customer-portal", "Khanh", "CP-009", ok=False).stdout)
        out = run(self.ws, "go", "customer-portal", "Khanh").stdout
        self.assertIn("D1", out)
        rows = (self.p / "deploys.md").read_text()
        self.assertRegex(rows, r"\| D1 \| production \| Khanh \| \d{4}-\d\d-\d\d \d\d:\d\d \| CP-001 \|  \|")
        self.assertNotIn("CP-002", rows)
        self.assertIn("CP-002", run(self.ws, "inbox").stdout)
        self.assertNotIn("CP-001", run(self.ws, "inbox").stdout)
        self.assertIn("CP-001 is not waiting for a go", run(self.ws, "go", "customer-portal", "Khanh", "CP-001", ok=False).stdout)
        run(self.ws, "go", "customer-portal", "Khanh", "CP-002")
        self.assertIn("| D2 | production | Khanh |", (self.p / "deploys.md").read_text())
        self.assertRegex((self.p / "deploys.md").read_text(), r"\| CP-002 \| CP-002 \|")
        run(self.ws, "check")

    def test_ship_exit_needs_the_deploy_values_points_and_lesson(self):
        f = self.item()
        t = self.ready_to_ship(f)
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("no go yet", r)
        run(self.ws, "go", "customer-portal", "Khanh")
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        for need in ("D1", "Commit", "Seen after deploy", "Actual points", "Lesson"):
            self.assertIn(need, r)
        self.deploy("D1", self.head(t))
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 on 2026-12-23 | yes |")
        setline(f, "Actual points", "5")
        setline(f, "Lesson", "none")
        self.assertIn("ship -> done", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        run(self.ws, "board")
        self.assertNotIn("CP-001", (self.p / "backlog.md").read_text())

    def test_rollback_returns_the_item_to_build(self):
        f = self.item()
        t = self.ready_to_ship(f)
        run(self.ws, "go", "customer-portal", "Khanh")
        self.deploy("D1", self.head(t), values="0 orders tagged", result="rolled back, 2026-12-23")
        self.assertIn("ship -> build", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        self.assertIn("- Stage: build", f.read_text())
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("rolled back in D1", r)
        self.assertIn("Lesson", r)
        sha = self.commit(t, files={"tests/test_zero.py": "def test_zero_tagged():\n    pass\n"})
        run(self.ws, "prove", "customer-portal", "CP-001")
        setline(f, "Commit reviewed", sha)
        setline(f, "Lesson", "tests/test_zero.py::test_zero_tagged")
        self.assertIn("build -> ship", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        self.assertIn("say go to deploy CP-001", run(self.ws, "inbox").stdout)

    def test_each_release_stage_gets_its_own_go(self):
        setline(self.p / "overview.md", "Release stages", "staging, production")
        f = self.item()
        t = self.ready_to_ship(f)
        self.assertIn("name the stage", run(self.ws, "go", "customer-portal", "Khanh", ok=False).stdout)
        self.assertIn("production: not before staging", run(self.ws, "go", "customer-portal", "Khanh", "production", ok=False).stdout)
        run(self.ws, "go", "customer-portal", "Khanh", "staging")
        self.deploy("D1", self.head(t))
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 | yes |")
        setline(f, "Actual points", "5")
        setline(f, "Lesson", "none")
        self.assertIn("production", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)
        self.assertIn("say go to deploy (production) CP-001", run(self.ws, "inbox").stdout)
        run(self.ws, "go", "customer-portal", "Khanh", "production")
        self.deploy("D2", self.head(t))
        self.assertIn("ship -> done", run(self.ws, "advance", "customer-portal", "CP-001").stdout)

    def test_release_stages_in_prose_are_refused_not_ignored(self):
        setline(self.p / "overview.md", "Release stages", "stage 1 team, then stage 4 everyone. Money changes also go through stage 2.")
        self.ready_to_ship(self.item())
        self.assertIn("Release stages", run(self.ws, "go", "customer-portal", "Khanh", ok=False).stdout)


class CanMerge(ItemHelpers, Base):
    def test_agents_merge_only_what_the_overview_allows(self):
        f = self.item()
        self.ready_to_ship(f)
        r = run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("Agents merge", r)
        self.assertIn("Merging deploys by itself", r)
        self.merge_rules(deploys="yes")
        self.assertIn("deploys", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)
        self.merge_rules()
        self.assertIn("yes: agents may merge CP-001", run(self.ws, "can-merge", "customer-portal", "CP-001").stdout)
        setline(self.p / "overview.md", "What agents may do alone", "open PRs (never merge)")
        r = run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("overview.md:", r)
        self.assertIn("a person merges", r)
        setline(self.p / "overview.md", "What agents may do alone", "open PRs")
        setline(self.p / "overview.md", "Acceptance test command", "")
        self.assertIn("Acceptance test command", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)

    def test_refused_before_ship_and_when_the_build_checks_fail(self):
        self.merge_rules()
        f = self.item()
        self.assertIn("at design", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)
        t = self.ready_to_ship(f)
        self.commit(t)
        self.assertIn("run prove again", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)

    def test_an_item_that_cannot_be_undone_waits_for_the_owner_to_name_it(self):
        self.merge_rules()
        f = self.item("refund-cap")
        self.ready_to_ship(f, undo="no")
        self.assertIn("name it in a go", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)
        a = self.item("bulk-tags")
        self.ready_to_ship(a)
        run(self.ws, "go", "customer-portal", "Khanh")
        self.assertIn("name it in a go", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)
        run(self.ws, "go", "customer-portal", "Khanh", "CP-001")
        self.assertIn("yes: agents may merge CP-001", run(self.ws, "can-merge", "customer-portal", "CP-001").stdout)

    def test_a_rollback_or_incident_without_its_failing_case_blocks_merges(self):
        self.merge_rules()
        a = self.item("bulk-tags")
        t = self.ready_to_ship(a)
        run(self.ws, "go", "customer-portal", "Khanh")
        d = self.p / "deploys.md"
        d.write_text(re.sub(r"^(\| D1 \|(?:[^|]*\|){5}).*$", lambda m: m.group(1) + f" {self.head(t)} | 0 | rolled back |", d.read_text(), flags=re.M))
        run(self.ws, "advance", "customer-portal", "CP-001")
        b = self.item("other-tags")
        self.ready_to_ship(b)
        r = run(self.ws, "can-merge", "customer-portal", "CP-002", ok=False).stdout
        self.assertIn("CP-001 was rolled back in D1", r)
        setline(a, "Lesson", "tests/test_tags.py::test_empty_list")
        run(self.ws, "can-merge", "customer-portal", "CP-002")
        run(self.ws, "new-incident", "customer-portal", "login-loop")
        inc = first(self.p / "incidents")
        setline(inc, "Status", "closed")
        self.assertIn("CP-INC-001", run(self.ws, "can-merge", "customer-portal", "CP-002", ok=False).stdout)
        setline(inc, "Reproduced", "tests/test_login.py::test_loop")
        run(self.ws, "can-merge", "customer-portal", "CP-002")
        c = self.old_cycle()
        fill(c / "cycle.md", "- Stage: plan", "- Stage: review")
        fill(c / "release.md", "- Released to everyone / rolled back (incident ID):", "- Released to everyone / rolled back (incident ID): rolled back")
        self.assertIn("CP-C001", run(self.ws, "can-merge", "customer-portal", "CP-002", ok=False).stdout)


class ReviewRound1(ItemHelpers, Base):
    """Checks that could be passed without the thing they check (the Codex review of 35876bf)."""

    def test_prove_and_can_merge_refuse_a_spike_branch(self):
        f, t, sha = self.built_item()
        git_in(t, "checkout", "-q", "-b", "spike/CP-P-001-quick-tags")
        self.assertIn("spike", run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout)
        git_in(t, "checkout", "-q", "feat/CP-001-bulk-tags")
        run(self.ws, "advance", "customer-portal", "CP-001")
        self.merge_rules()
        git_in(t, "checkout", "-q", "spike/CP-P-001-quick-tags")
        self.assertIn("spike", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)

    def test_build_needs_the_proof_prove_made(self):
        f, t, sha = self.built_item()
        f.write_text(f.read_text().replace("| CP-001-proof/AC2.log |", "| ../overview.md |"))
        self.refused("AC2: proof file")
        f.write_text(f.read_text().replace("| ../overview.md |", "| CP-001-proof/AC2.log |"))
        (f.parent / "CP-001-proof" / "AC2.log").write_text("Criterion: AC2\nCommit: 0000000\nPasses needed in a row: 2\n")
        self.refused("AC2: proof file")
        run(self.ws, "prove", "customer-portal", "CP-001")
        setline(f, "Output comes from a model", "yes")
        setline(f, "Evals", "v3, 40 of 40 pass")
        self.refused("3 passes in a row")

    def test_merge_settings_must_be_a_plain_yes_or_no(self):
        self.ready_to_ship(self.item())
        self.merge_rules(agents="yes / no")
        self.assertIn("Agents merge", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)
        self.merge_rules(deploys="no / yes")
        self.assertIn("Merging deploys", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)
        self.merge_rules()
        run(self.ws, "can-merge", "customer-portal", "CP-001")

    def test_ship_needs_the_owners_go_on_the_deploy_row(self):
        f = self.item()
        t = self.ready_to_ship(f)
        run(self.ws, "go", "customer-portal", "Khanh")
        self.shipped(f, t)
        d = self.p / "deploys.md"
        d.write_text(d.read_text().replace("| D1 | production | Khanh |", "| D1 | production | Lan |"))
        self.refused("go by Lan")
        g = self.item("refund-cap")
        tg = self.ready_to_ship(g, undo="no")
        run(self.ws, "go", "customer-portal", "Khanh", "CP-002")
        self.shipped(g, tg, "D2")
        d.write_text(re.sub(r"^(\| D2 \|(?:[^|]*\|){4}) CP-002 \|", r"\1  |", d.read_text(), flags=re.M))
        self.refused("named", "CP-002")

    def test_a_recorded_rollback_blocks_merges_before_advance(self):
        self.merge_rules()
        t = self.ready_to_ship(self.item("bulk-tags"))
        run(self.ws, "go", "customer-portal", "Khanh")
        self.deploy("D1", self.head(t), values="0", result="rolled back")
        self.ready_to_ship(self.item("other-tags"))
        self.assertIn("CP-001", run(self.ws, "can-merge", "customer-portal", "CP-002", ok=False).stdout)

    def test_after_a_rollback_every_stage_needs_a_new_go(self):
        setline(self.p / "overview.md", "Release stages", "staging, production")
        f = self.item()
        t = self.ready_to_ship(f)
        run(self.ws, "go", "customer-portal", "Khanh", "staging")
        self.deploy("D1", self.head(t))
        run(self.ws, "go", "customer-portal", "Khanh", "production")
        self.deploy("D2", self.head(t), values="0", result="rolled back")
        run(self.ws, "advance", "customer-portal", "CP-001")
        sha = self.commit(t, files={"tests/test_zero.py": "def test_zero():\n    pass\n"})
        run(self.ws, "prove", "customer-portal", "CP-001")
        setline(f, "Commit reviewed", sha)
        setline(f, "Lesson", "tests/test_zero.py::test_zero")
        run(self.ws, "advance", "customer-portal", "CP-001")
        self.assertIn("not before staging", run(self.ws, "go", "customer-portal", "Khanh", "production", ok=False).stdout)

    def test_an_incident_reproduced_no_blocks_merges(self):
        self.merge_rules()
        self.ready_to_ship(self.item())
        run(self.ws, "new-incident", "customer-portal", "login-loop")
        setline(first(self.p / "incidents"), "Reproduced", "no")
        self.assertIn("CP-INC-001", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)

    def test_a_blocking_finding_is_fixed_on_a_commit(self):
        f, t, sha = self.built_item()
        add_rows(f, FIND, ["F1", "clipped at 390 px", "list.tsx:4", "yes", sha, "pending"])
        self.refused("F1")

    def test_round_two_with_open_blockers_goes_to_the_owner(self):
        f, t, sha = self.built_item()
        setline(f, "Round", "2")
        add_rows(f, FIND, ["F1", "clipped at 390 px", "list.tsx:4", "yes", sha, ""])
        self.assertIn("CP-001: the review is at round 2 with blocking findings open: decide", run(self.ws, "inbox").stdout)
        setline(f, "Round", "3")
        setline(f, "Owner's call after round 2", "stop")
        self.refused("stop")

    def test_challenge_and_panel_need_distinct_rounds_and_runners(self):
        f = self.item()
        self.design(f, points=8)
        add_rows(f, CHAL, ["1", "Codex, gpt-6.3-astra", "no limit", "limit 50"], ["1", "Codex, gpt-6.3-astra", "no limit", "limit 50"])
        self.refused("challenge")
        f.write_text(f.read_text().replace("| 1 | Codex, gpt-6.3-astra | no limit | limit 50 |\n| 1 |", "| 1 | Codex, gpt-6.3-astra | no limit |  |\n| 2 |"))
        self.refused("What changed")
        g, t, sha = self.built_item("other-tags", points=8)
        g.write_text(g.read_text().replace("| Claude, Fable 5.2 | yes |", "| Codex, gpt-6.3-astra | yes |").replace("| Claude, Opus 5.5 | yes |", "| Codex, gpt-6.3-astra | yes |"))
        self.refused("panel of 3", "CP-002")

    def test_failed_rollback_schema_and_evals_are_refused(self):
        f, t, sha = self.built_item(schema="yes", model="yes")
        setline(f, "Rollback tried", "failed")
        self.refused("Rollback tried")
        setline(f, "Rollback tried", "2026-12-22, revert on staging, old list came back")
        setline(f, "Old version wrote and no new data was lost", "failed, data was lost")
        self.refused("Old version wrote")
        setline(f, "Old version wrote and no new data was lost", "2026-12-22, v1 wrote 3 rows, all new fields kept")
        setline(f, "Evals", "v1 did not pass")
        self.refused("Evals")

    def test_changed_tests_are_checked_again_at_build(self):
        f, t, sha = self.built_item(files={"tests/test_tags.py": "def test_tags():\n    assert 1\n"})
        self.refused("tests/test_tags.py")
        f.write_text(re.sub(r"^\| tests/test_tags.py \|.*\n", "", f.read_text(), flags=re.M))
        self.refused("tests/test_tags.py")

    def test_secret_scan_reads_non_ascii_file_names(self):
        f, t, sha = self.built_item(files={"caf\u00e9.py": "pass" + 'word = "hunter2hunter2"\n'})
        self.assertIn("found 1", f.read_text())

    def test_ship_needs_real_values_as_expected(self):
        f = self.item()
        t = self.ready_to_ship(f)
        run(self.ws, "go", "customer-portal", "Khanh")
        self.shipped(f, t)
        fill(f, "| at least 1 | 4 | yes |", "| at least 1 | 0 | no |")
        self.refused("As expected")

    def test_design_and_slices_need_their_evidence(self):
        f = self.item()
        self.design(f)
        setline(f, "Request", "")
        setline(f, "Sharpened request", "")
        fill(f, "| orders tagged per day | admin report |", "| orders tagged per day |  |")
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        for need in ("Request", "Sharpened request", "where it is read"):
            self.assertIn(need, r)
        g, t, sha = self.built_item("other-tags")
        fill(g, "| pass | AC1 log |", "| pass |  |")
        self.refused("slice 1: no output", "CP-002")

    def test_stop_needs_who_and_why(self):
        self.item()
        self.assertIn("who and why", run(self.ws, "stop", "customer-portal", "CP-001", " ", " ", ok=False).stdout)

    def test_inbox_lists_owner_questions_at_build(self):
        f = self.item("fix-total", points=2, undo=True)
        add_rows(f, Q, ["Which total, net or gross?", ""])
        self.assertIn("CP-001: answer the open questions", run(self.ws, "inbox").stdout)

    def test_board_counts_item_effort(self):
        f = self.item()
        add_rows(f, "### Effort log" if "### Effort log" in f.read_text() else "## Effort log", ["design", "Claude", "Opus 5.5", "", "high", "3"])
        run(self.ws, "board")
        self.assertRegex((self.ws / "portfolio.md").read_text(), r"\| customer-portal \(CP\) \|.*\| 3 /")


class ReviewRound2(ItemHelpers, Base):
    """The Codex review of 2317695."""

    def test_two_merge_lines_are_unclear_so_a_person_merges(self):
        self.merge_rules()
        self.ready_to_ship(self.item())
        ov = self.p / "overview.md"
        ov.write_text(ov.read_text() + "\n- Agents merge: no\n")
        self.assertIn("Agents merge", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)

    def test_pending_is_not_done(self):
        self.merge_rules()
        f = self.item()
        self.ready_to_ship(f)
        run(self.ws, "new-incident", "customer-portal", "login-loop")
        setline(first(self.p / "incidents"), "Reproduced", "pending")
        self.assertIn("CP-INC-001", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)
        g, t, sha = self.built_item("other-tags")
        setline(g, "Rollback tried", "pending")
        self.refused("Rollback tried", "CP-002")

    def test_a_fix_commit_is_real_and_after_the_finding(self):
        f, t, sha = self.built_item()
        add_rows(f, FIND, ["F1", "clipped at 390 px", "list.tsx:4", "yes", sha, "deadbee"])
        self.refused("F1")
        fix = self.commit(t)
        f.write_text(f.read_text().replace("| deadbee |", f"| {fix} |"))
        run(self.ws, "prove", "customer-portal", "CP-001")
        setline(f, "Commit reviewed", fix)
        run(self.ws, "advance", "customer-portal", "CP-001")

    def test_the_owners_call_stop_or_pending_holds_build(self):
        f, t, sha = self.built_item()
        setline(f, "Owner's call after round 2", "stop")
        self.refused("stop")
        setline(f, "Round", "3")
        setline(f, "Owner's call after round 2", "pending")
        self.refused("Owner's call")

    def test_panel_runners_are_named_agents(self):
        f, t, sha = self.built_item(points=8)
        f.write_text(f.read_text().replace("| Claude, Fable 5.2 | yes |", "| none | yes |").replace("| Claude, Opus 5.5 | yes |", "| pending | yes |"))
        self.refused("panel of 3")

    def test_lost_data_and_low_eval_scores_are_refused(self):
        f, t, sha = self.built_item(schema="yes", model="yes")
        setline(f, "Old version wrote and no new data was lost", "data lost")
        self.refused("Old version wrote")
        setline(f, "Old version wrote and no new data was lost", "2026-12-22, v1 wrote 3 rows, all new fields kept")
        setline(f, "Evals", "v3, 0 of 40 pass")
        self.refused("Evals")

    def test_a_changed_test_needs_agreement_again_after_it_changes(self):
        f, t, sha = self.built_item(files={"tests/test_tags.py": "def test_tags():\n    assert 1\n"})
        fill(f, "| tests/test_tags.py |  |  |", "| tests/test_tags.py | the old assert checked nothing | yes |")
        sha = self.commit(t, files={"tests/test_tags.py": "def test_tags():\n    assert 2\n"})
        run(self.ws, "prove", "customer-portal", "CP-001")
        setline(f, "Commit reviewed", sha)
        self.refused("tests/test_tags.py")

    def test_secret_scan_reads_its_log_and_a_failed_diff_is_not_clean(self):
        f, t, sha = self.built_item(files={"keys.py": "pass" + 'word = "hunter2hunter2"\n'})
        setline(f, "Secret scan", f"clean at {sha}")
        self.refused("Secret scan")
        g, tg, sg = self.built_item("other-tags")
        git_in(tg, "checkout", "-q", "--orphan", "feat/CP-002-loose")
        sg = self.commit(tg)
        self.assertIn("not run", run(self.ws, "prove", "customer-portal", "CP-002", ok=False).stdout)

    def test_a_run_that_changes_tracked_files_fails(self):
        f, t, sha = self.built_item()
        sha = self.commit(t, fail="dirty")
        r = run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("changed tracked files", r)

    def test_proof_is_tied_to_its_criterion_and_a_real_screenshot(self):
        f, t, sha = self.built_item()
        proof = f.parent / "CP-001-proof"
        (proof / "AC2.log").write_text((proof / "AC1.log").read_text())
        self.refused("AC2: proof file")
        run(self.ws, "prove", "customer-portal", "CP-001")
        fill(f, "Then the tags show", "Then the tags show in red")
        self.refused("AC1: proof file")
        self.commit(t, fail="emptypng")
        self.assertIn("AC1 fail", run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout)

    def test_a_failing_slice_after_a_blank_line_counts(self):
        f, t, sha = self.built_item()
        fill(f, "| 1 | end to end: tag one row and see it | pass | AC1 log |", "| 1 | end to end: tag one row and see it | pass | AC1 log |\n\n| 2 | paging | fail | AC2 log |")
        self.refused("slice 2: graded fail")

    def test_points_raised_past_3_need_the_whole_design(self):
        f = self.item("fix-total", points=2, undo=True)
        t = self.tree(f)
        sha = self.commit(t)
        self.design(f, points=2)
        setline(f, "Sharpened request", "")
        setline(f, "Summary posted to the owner", "")
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.built(f, t)
        self.review(f, sha)
        setline(f, "Points", "5")
        self.refused("Sharpened request")

    def test_can_be_undone_yes_and_no_at_once_is_unclear(self):
        f = self.item()
        self.design(f)
        setline(f, "Can be undone", "yes / no")
        self.refused("Can be undone")

    def test_review_lines_that_say_they_were_not_done_are_refused(self):
        f, t, sha = self.built_item()
        setline(f, "Given to the reviewer", "only the builder notes")
        self.refused("Given to the reviewer")
        setline(f, "Given to the reviewer", "request, criteria, reference and commit, in a new session")
        setline(f, "Tried and compared", "not run")
        self.refused("Tried and compared")

    def test_a_named_go_must_be_a_whole_go(self):
        self.merge_rules()
        f = self.item("refund-cap")
        self.ready_to_ship(f, undo="no")
        run(self.ws, "go", "customer-portal", "Khanh", "CP-001")
        d = self.p / "deploys.md"
        d.write_text(re.sub(r"\| \d{4}-\d\d-\d\d \d\d:\d\d \|", "|  |", d.read_text()))
        self.assertIn("name it in a go", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)

    def test_no_owner_no_go(self):
        self.ready_to_ship(self.item())
        setline(self.p / "overview.md", "Owner", "")
        self.assertIn("owner", run(self.ws, "go", "customer-portal", " ", ok=False).stdout)

    def test_the_next_stage_waits_for_a_whole_earlier_deploy(self):
        setline(self.p / "overview.md", "Release stages", "staging, production")
        f = self.item()
        t = self.ready_to_ship(f)
        run(self.ws, "go", "customer-portal", "Khanh", "staging")
        d = self.p / "deploys.md"
        d.write_text(re.sub(r"^(\| D1 \|(?:[^|]*\|){5}).*$", r"\1  |  | ok |", d.read_text(), flags=re.M))
        self.assertIn("not before staging", run(self.ws, "go", "customer-portal", "Khanh", "production", ok=False).stdout)
        self.deploy("D1", self.head(t))
        fill(f, "| at least 1 |  |  |", "| at least 1 | 0 | no |")
        self.assertIn("not before staging", run(self.ws, "go", "customer-portal", "Khanh", "production", ok=False).stdout)

    def test_ship_needs_its_expected_values_and_numbers_are_compared(self):
        f = self.item()
        t = self.ready_to_ship(f)
        run(self.ws, "go", "customer-portal", "Khanh")
        self.shipped(f, t)
        fill(f, "| at least 1 | 4 | yes |", "| at least 1 | 0 | yes |")
        self.refused("at least 1")
        f.write_text(re.sub(r"^\| orders tagged per day .*\n", "", f.read_text(), flags=re.M))
        self.refused("expected real values")

    def test_a_rollback_clears_the_proof(self):
        f = self.item()
        t = self.ready_to_ship(f)
        run(self.ws, "go", "customer-portal", "Khanh")
        self.deploy("D1", "0123456789ab", values="0", result="rolled back")
        run(self.ws, "advance", "customer-portal", "CP-001")
        setline(f, "Lesson", "tests/test_tags.py::test_zero")
        self.refused("no passing run")

    def test_going_over_the_effort_budget_holds_build_and_merge(self):
        self.merge_rules()
        setline(self.p / "overview.md", "Effort budget per item", "1")
        f, t, sha = self.built_item()
        add_rows(f, "## Effort log", ["build", "Claude", "Opus 5.5", "", "high", "3"])
        self.refused("effort budget")
        setline(f, "Over budget?", "yes, Khanh, 2026-12-22")
        run(self.ws, "advance", "customer-portal", "CP-001")

    def test_open_5x_intake_points_to_new_item(self):
        i = self.old_intake()
        fill(i, "Final score:", "Final score: 2")
        self.assertIn("new-item", run(self.ws, "inbox").stdout)


ENTRY = ["feature", "clear-goal", "no-money", "no-personal-data", "no-security"]


class PrototypeHelpers:
    def proto(self, name="quick-tags", words=ENTRY, ready=True):
        r = run(self.ws, "new-prototype", "customer-portal", name, *words, ok=False)
        found = sorted((self.p / "prototypes").glob(f"*-{name}.md")) if (self.p / "prototypes").exists() else []
        if r.returncode or not found:
            return None, r
        f = found[-1]
        if ready:
            fill(f, "- From (who asked, where):", "- From (who asked, where): Lan, support chat")
            fill(f, "- Request (copied word for word):", "- Request (copied word for word): Let users tag orders / customers in bulk.")
            fill(f, "- [ ] Runs only in", "- [x] Runs only in")
            fill(f, "- [ ] Fake or copied data only", "- [x] Fake or copied data only")
            setline(f, "Sandbox or preview location", f"spike/CP-P-001-{name}, preview at https://preview.example.test/p1")
            setline(f, "Data used", "fake, 20 made-up orders from a fixture")
        return f, r

    def decide(self, f, decision, by="Khanh", notes="Tagging felt quick / the bulk bar hid the filter.", reason=""):
        t = f.read_text()
        t = t.replace("- Tried by:", f"- Tried by: {by}", 1) if "- Tried by: " not in t else t
        t = t.replace("- Tryout notes:", f"- Tryout notes: {notes}", 1) if "- Tryout notes: " not in t else t
        t = t.replace("- Decision (keep, change or drop):", f"- Decision (keep, change or drop): {decision}", 1)
        t = t.replace("- Decided by (only the product owner can keep):", f"- Decided by (only the product owner can keep): {by}", 1)
        if reason:
            t = t.replace("- Drop reason (one line):", f"- Drop reason (one line): {reason}", 1)
        f.write_text(t)

    def end(self, f, when):
        t = f.read_text()
        f.write_text(re.sub(r"^- Time box end:.*$", f"- Time box end: {when}", t, count=1, flags=re.M))


class Prototype(PrototypeHelpers, Base):
    def test_new_prototype_needs_the_entry_check(self):
        f, r = self.proto(words=[])
        self.assertIsNone(f)
        self.assertIn("start as an item", r.stdout)
        for word in ENTRY:
            f, r = self.proto(words=[w for w in ENTRY if w != word])
            self.assertIsNone(f, word)
            self.assertIn(word, r.stdout)
        f, r = self.proto(words=ENTRY + ["no-tests"])
        self.assertIsNone(f)
        self.assertIn("no-tests", r.stdout)
        f, r = self.proto()
        self.assertRegex(f.name, r"^\d{4}-\d\d-\d\d-CP-P-001-quick-tags\.md$")
        t = f.read_text()
        self.assertIn("- Stage: prototype", t)
        self.assertIn("- Owner: Khanh", t)
        s = load_spiral()
        for line in s.PROTOTYPE_ENTRY.values():
            self.assertIn(f"- [x] {line}", t)
        start = s.parse_when(re.search(r"^- Time box start: (.+)$", t, re.M).group(1))
        end = s.parse_when(re.search(r"^- Time box end: (.+)$", t, re.M).group(1))
        self.assertEqual(end, s.add_working_days(start, s.PROTOTYPE_TIME_BOX_DAYS))
        run(self.ws, "check")
        f2, _ = self.proto("other-tags")
        self.assertIn("CP-P-002", f2.name)
        run(self.ws, "new-item", "customer-portal", "typo")
        self.assertTrue(list((self.p / "items").glob("*-CP-001-typo.md")))

    def test_personal_data_line_names_customer_records(self):
        s = load_spiral()
        self.assertIn("orders", s.PROTOTYPE_ENTRY["no-personal-data"])
        self.assertIn("wording", s.PROTOTYPE_ENTRY["feature"])

    def test_time_box_is_one_working_day(self):
        s = load_spiral()
        self.assertEqual(s.PROTOTYPE_TIME_BOX_DAYS, 1)
        fri = s.parse_when("2026-12-18 15:00")
        self.assertEqual(s.add_working_days(fri, 1), s.parse_when("2026-12-21 15:00"))
        self.assertEqual(s.add_working_days(s.parse_when("2026-12-21 09:30"), 1), s.parse_when("2026-12-22 09:30"))

    def test_tryout_needs_location_data_guards_and_time(self):
        f, _ = self.proto(ready=False)
        r = run(self.ws, "advance", "customer-portal", "CP-P-001", ok=False)
        for need in ("Sandbox or preview location", "Data used", "Runs only in", "Fake or copied data only", "Request"):
            self.assertIn(need, r.stdout)
        self.assertIn("- Stage: prototype", f.read_text())
        f, _ = self.proto("real-tags")
        setline(f, "Data used", "copied from the production orders table")
        self.assertIn("production", run(self.ws, "advance", "customer-portal", "CP-P-002", ok=False).stdout)
        setline(f, "Data used", "real customer orders")
        self.assertIn("Data used", run(self.ws, "advance", "customer-portal", "CP-P-002", ok=False).stdout)
        setline(f, "Data used", "fake, made-up orders")
        setline(f, "Sandbox or preview location", "deployed to production")
        self.assertIn("never", run(self.ws, "advance", "customer-portal", "CP-P-002", ok=False).stdout)
        setline(f, "Sandbox or preview location", "main")
        self.assertIn("default branch", run(self.ws, "advance", "customer-portal", "CP-P-002", ok=False).stdout)
        setline(f, "Sandbox or preview location", "spike/CP-P-002-real-tags")
        fill(f, "- [x] Touches no security setting", "- [ ] Touches no security setting")
        self.assertIn("entry check", run(self.ws, "advance", "customer-portal", "CP-P-002", ok=False).stdout)
        fill(f, "- [ ] Touches no security setting", "- [x] Touches no security setting")
        self.end(f, "2026-01-02 10:00")
        r = run(self.ws, "advance", "customer-portal", "CP-P-002", ok=False)
        self.assertIn("time box ran out", r.stdout)
        self.assertIn("- Stage: prototype", f.read_text())
        self.end(f, "2999-01-01 10:00")
        self.assertIn("prototype -> tryout", run(self.ws, "advance", "customer-portal", "CP-P-002").stdout)

    def test_guard_words_in_its_own_name_or_a_denial_pass(self):
        f, _ = self.proto("live-release-notes")
        setline(f, "Sandbox or preview location", "spike/CP-P-001-live-release-notes on the preview site")
        setline(f, "Data used", "fake, no real customer data")
        self.assertIn("prototype -> tryout", run(self.ws, "advance", "customer-portal", "CP-P-001").stdout)
        f, _ = self.proto("other-notes")
        setline(f, "Data used", "copied real customer records")
        self.assertIn("real customer data", run(self.ws, "advance", "customer-portal", "CP-P-002", ok=False).stdout)

    def test_check_and_inbox_flag_a_run_out_time_box(self):
        f, _ = self.proto()
        run(self.ws, "check")
        self.end(f, "2026-01-02 10:00")
        self.assertIn("past its time box", run(self.ws, "check", ok=False).stdout)
        self.assertIn("time box ran out", run(self.ws, "inbox").stdout)
        run(self.ws, "board")
        self.assertIn("| CP-P-001 | prototype | prototype, time box ran out |", (self.p / "backlog.md").read_text())
        self.assertIn("product owner", run(self.ws, "extend", "customer-portal", "CP-P-001", "Lan", ok=False).stdout)
        self.assertIn("extend", run(self.ws, "extend", "customer-portal", "CP-P-001", "Khanh").stdout)
        t = f.read_text()
        self.assertIn("- Extension granted by (the owner, once): Khanh", t)
        s = load_spiral()
        self.assertGreater(s.parse_when(re.search(r"^- Extension new end: (.+)$", t, re.M).group(1)), s.now())
        run(self.ws, "check")
        self.assertNotIn("time box ran out", run(self.ws, "inbox").stdout)
        self.assertIn("already", run(self.ws, "extend", "customer-portal", "CP-P-001", "Khanh", ok=False).stdout)
        self.assertIn("prototype -> tryout", run(self.ws, "advance", "customer-portal", "CP-P-001").stdout)

    def test_keep_of_a_5x_prototype_records_its_item(self):
        f, _ = self.proto()
        f.write_text(f.read_text().replace("- Item opened on keep:", "- Intake opened on keep:"))
        run(self.ws, "advance", "customer-portal", "CP-P-001")
        self.decide(f, "keep")
        run(self.ws, "advance", "customer-portal", "CP-P-001")
        self.assertIn("- Item opened on keep: CP-001", f.read_text())
        self.assertIn("item CP-001,", run(self.ws, "advance", "customer-portal", "CP-P-001", ok=False).stdout)

    def test_keep_by_owner_opens_an_item_at_design(self):
        f, _ = self.proto()
        run(self.ws, "advance", "customer-portal", "CP-P-001")
        self.assertIn("try the prototype", run(self.ws, "inbox").stdout)
        self.assertIn("keep, change or drop", run(self.ws, "advance", "customer-portal", "CP-P-001", ok=False).stdout)
        self.decide(f, "keep", by="Lan")
        r = run(self.ws, "advance", "customer-portal", "CP-P-001", ok=False)
        self.assertIn("product owner", r.stdout)
        self.assertFalse((self.p / "items").exists() and list((self.p / "items").glob("*.md")))
        f.write_text(f.read_text().replace("(only the product owner can keep): Lan", "(only the product owner can keep): Khanh"))
        r = run(self.ws, "advance", "customer-portal", "CP-P-001")
        self.assertIn("tryout -> accepted", r.stdout)
        self.assertIn("CP-001", r.stdout)
        item = first(self.p / "items")
        it = item.read_text()
        self.assertIn("-CP-001-quick-tags.md", item.name)
        self.assertIn("- Stage: design", it)
        self.assertIn("- From (who asked, where; the prototype or 5.x intake ID when it came from one): Lan, support chat; prototype CP-P-001", it)
        self.assertIn("- Request (copied word for word): Let users tag orders / customers in bulk.", it)
        self.assertIn("Tryout notes from CP-P-001: Tagging felt quick / the bulk bar hid the filter.", it)
        self.assertIn("- Item opened on keep: CP-001", f.read_text())
        self.assertIn("| keep | Khanh |", f.read_text())
        run(self.ws, "check")
        run(self.ws, "board")
        self.assertNotIn("CP-P-001", (self.p / "backlog.md").read_text())
        self.assertIn("CP-001", (self.p / "backlog.md").read_text())

    def test_change_goes_back_to_prototype_with_the_same_time_box(self):
        f, _ = self.proto()
        end = re.search(r"^- Time box end: (.+)$", f.read_text(), re.M).group(1)
        run(self.ws, "advance", "customer-portal", "CP-P-001")
        self.decide(f, "change", by="Lan", notes="Put the bulk bar under the filter.")
        self.assertIn("tryout -> prototype", run(self.ws, "advance", "customer-portal", "CP-P-001").stdout)
        t = f.read_text()
        self.assertIn(f"- Time box end: {end}", t)
        self.assertRegex(t, r"(?m)^- Decision \(keep, change or drop\):\s*$")
        self.assertIn("| change | Lan | Put the bulk bar under the filter. |", t)
        self.assertFalse((self.p / "items").exists() and list((self.p / "items").glob("*.md")))

    def test_drop_needs_a_reason(self):
        f, _ = self.proto()
        run(self.ws, "advance", "customer-portal", "CP-P-001")
        self.decide(f, "drop", by="Lan")
        self.assertIn("Drop reason", run(self.ws, "advance", "customer-portal", "CP-P-001", ok=False).stdout)
        fill(f, "- Drop reason (one line):", "- Drop reason (one line): (asked) nobody tags in bulk / not worth it")
        self.assertIn("tryout -> dropped", run(self.ws, "advance", "customer-portal", "CP-P-001").stdout)
        self.assertIn("already dropped", run(self.ws, "advance", "customer-portal", "CP-P-001", ok=False).stdout)

    def test_nothing_moves_a_prototype_past_its_handoff(self):
        f, _ = self.proto()
        self.assertIn("prove is for items", run(self.ws, "prove", "customer-portal", "CP-P-001", ok=False).stdout)
        self.assertIn("can-merge is for items", run(self.ws, "can-merge", "customer-portal", "CP-P-001", ok=False).stdout)
        self.assertIn("stop", run(self.ws, "stop", "customer-portal", "CP-P-001", "Khanh", "x", ok=False).stdout)
        run(self.ws, "advance", "customer-portal", "CP-P-001")
        self.decide(f, "keep")
        run(self.ws, "advance", "customer-portal", "CP-P-001")
        r = run(self.ws, "advance", "customer-portal", "CP-P-001", ok=False)
        self.assertIn("already accepted", r.stdout)
        self.assertIn("CP-001", r.stdout)
        for stage in ("build", "ship", "release", "design"):
            f.write_text(re.sub(r"^- Stage: \w+", f"- Stage: {stage}", f.read_text(), count=1, flags=re.M))
            self.assertIn("'- Stage:' must be one of prototype, tryout, accepted, dropped", run(self.ws, "check", ok=False).stdout)
            self.assertNotIn(" -> ", run(self.ws, "advance", "customer-portal", "CP-P-001", ok=False).stdout)

    def test_a_prototype_kept_on_5x_names_its_intake(self):
        f, _ = self.proto()
        run(self.ws, "advance", "customer-portal", "CP-P-001")
        self.decide(f, "keep")
        run(self.ws, "advance", "customer-portal", "CP-P-001")
        f.write_text(re.sub(r"^- Item opened on keep:.*$", "- Intake opened on keep: CP-IN-001", f.read_text(), count=1, flags=re.M))
        r = run(self.ws, "advance", "customer-portal", "CP-P-001", ok=False)
        self.assertIn("already accepted", r.stdout)
        self.assertIn("intake CP-IN-001", r.stdout)

    def test_check_flags_a_prototype_branch_merged_to_the_default_branch(self):
        self.proto()
        repo = self.tmp / "repos" / "customer-portal"
        repo.mkdir(parents=True)
        git_in(repo, "init", "-q", "-b", "main")
        git_in(repo, "commit", "-q", "--allow-empty", "-m", "first")
        git_in(repo, "branch", "spike/CP-P-001-quick-tags")
        run(self.ws, "check")
        git_in(repo, "checkout", "-q", "spike/CP-P-001-quick-tags")
        git_in(repo, "commit", "-q", "--allow-empty", "-m", "prototype")
        git_in(repo, "checkout", "-q", "main")
        run(self.ws, "check")
        git_in(repo, "merge", "-q", "--no-ff", "-m", "Merge branch spike/CP-P-001-quick-tags", "spike/CP-P-001-quick-tags")
        r = run(self.ws, "check", ok=False)
        self.assertIn("CP-P-001", r.stdout)
        self.assertIn("merged to main", r.stdout)

    def test_check_flags_a_squash_merge_named_for_the_prototype(self):
        self.proto()
        repo = self.tmp / "repos" / "customer-portal"
        repo.mkdir(parents=True)
        git_in(repo, "init", "-q", "-b", "main")
        git_in(repo, "commit", "-q", "--allow-empty", "-m", "feat: CP-012 quick tags, reusing code from CP-P-001")
        git_in(repo, "commit", "-q", "--allow-empty", "-m", "feat: CP-P-0010 something else")
        run(self.ws, "check")
        git_in(repo, "commit", "-q", "--allow-empty", "-m", "spike: CP-P-001 quick tags (#12)")
        self.assertIn("merged to main", run(self.ws, "check", ok=False).stdout)


if __name__ == "__main__":
    unittest.main()
