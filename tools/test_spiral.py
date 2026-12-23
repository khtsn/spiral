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


GH = """import pathlib, subprocess, sys
here = pathlib.Path(__file__).parent
if sys.argv[1:3] == ["pr", "view"]:
    n = int(sys.argv[3].rstrip("/").rsplit("/", 1)[1])
    trees = [t for t in (here / "worktrees" / "customer-portal").glob(f"CP-{n:03d}-*") if not t.name.endswith("-second")]
    print(subprocess.run(["git", "rev-parse", "HEAD"], cwd=trees[0], capture_output=True, text=True).stdout.strip() if trees else "")
    sys.exit(0 if trees else 1)
ci = here / "ci.txt"
sys.exit(0 if ci.exists() and ci.read_text().strip() == "pass" else 1)
"""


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
        (self.tmp / "gh.py").write_text(GH)
        os.environ["SPIRAL_GH"] = f'"{sys.executable}" -I "{self.tmp / "gh.py"}"'

    def tearDown(self):
        os.environ.pop("SPIRAL_GH", None)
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

CHECK = """import pathlib, sys
print("all tests, lint, types and build")
sys.exit(1 if pathlib.Path("checkfail.txt").exists() or len(list(pathlib.Path(".").glob("*clash*.txt"))) > 1 else 0)
"""

BUG = """import pathlib, sys
sys.exit(0 if pathlib.Path("fixed.txt").exists() else 1)
"""

Q, CRIT, VAL = "| Owner question", "| ID | Criterion", "| Value | Where"
CHAL, SLICE, REV, FIND, DIFF = "| Challenge round", "| Slice |", "| Reviewer (agent", "| ID | Hit", "| Difference |"
APPROVED = '"go ahead with this plan", Khanh, 2026-12-22 10:00'
OFF = 'off: "no need to ask me", Khanh, 2026-12-20 09:00'


def panel(undo="yes"):
    return (("Codex, gpt-6.3-astra", undo), ("Claude, Fable 5.2", undo), ("Claude, Opus 5.5", undo))


def later(minutes=2):
    """A time a few minutes from now, in the workspace's time zone, as values read after a deploy carry it."""
    import datetime
    now = datetime.datetime.now(load_spiral().TZ).replace(tzinfo=None)
    return f"{now + datetime.timedelta(minutes=minutes):%Y-%m-%d %H:%M}"


class ItemHelpers:
    def item(self, name="bulk-tags", points=None, undo=False):
        run(self.ws, "new-item", "customer-portal", name, *([str(points)] if points else []), *(["can-undo"] if undo else []))
        return sorted((self.p / "items").glob(f"*-{name}.md"))[-1]

    def design(self, f, points=5, undo="yes", schema="no", model="no", challenge=0, unclear="no"):
        setline(f, "Points", points)
        setline(f, "Can be undone", undo)
        setline(f, "Right answer unclear", unclear)
        setline(f, "Schema changes", schema)
        setline(f, "Output comes from a model", model)
        setline(f, "Bug fix test", "none")
        setline(f, "Plan approved", APPROVED)
        setline(f, "Designed by", "Claude, Opus 5.5")
        setline(f, "Studied first", "tags.ts save path and 20 real order rows")
        setline(f, "Reference to compare with", "the live order list on a phone")
        setline(f, "Request", "Let support staff tag orders in bulk.")
        setline(f, "Sharpened request", "Support staff tag up to 50 orders at once.")
        add_rows(f, CRIT, ["AC1", "Given a list, When the user tags rows, Then the tags show", "screenshot", "", "", ""],
                 ["AC2", "Given tags, When the API is called, Then it returns them", "output", "", "", ""])
        add_rows(f, VAL, ["orders tagged per day", "admin report", "at least 1", "", ""])
        for n in range(1, challenge + 1):
            add_rows(f, CHAL, [str(n), "Codex, gpt-6.3-astra", f"finding {n}", f"change {n}"])

    def repo(self):
        """The product's main clone in <work>/repos, where can-deploy looks; main holds the acceptance test and the check."""
        r = self.tmp / "repos" / "customer-portal"
        if not r.exists():
            r.mkdir(parents=True)
            (r / "accept.py").write_text(ACCEPT)
            (r / "check.py").write_text(CHECK)
            (r / "fail.txt").write_text("")
            (r / "tests").mkdir()
            (r / "tests" / "test_tags.py").write_text("def test_tags():\n    assert True\n")
            git_in(r, "init", "-q", "-b", "main")
            git_in(r, "add", ".")
            git_in(r, "commit", "-q", "-m", "first")
            self.live = self.head(r)
            setline(self.p / "overview.md", "Acceptance test command", f'"{sys.executable}" -I accept.py')
            setline(self.p / "overview.md", "Check command", f'"{sys.executable}" -I check.py')
        return r

    def tree(self, f):
        """The item's worktree and branch from main, where checkout would put them."""
        name, iid = f.stem.split("-", 5)[5], self.id(f)
        t = self.tmp / "worktrees" / "customer-portal" / f"{iid}-{name}"
        t.parent.mkdir(parents=True, exist_ok=True)
        git_in(self.repo(), "worktree", "add", "-q", "-b", f"feat/{iid}-{name}", str(t), "main")
        return t

    def branch(self, t):
        return subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=t, capture_output=True, text=True).stdout.strip()

    def commit(self, t, fail="", files=None):
        """A commit with a real change: each worktree adds a line to its own file, so items never clash by accident."""
        (t / "fail.txt").write_text(fail)
        mine = t / f"{t.name}.txt"
        mine.write_text((mine.read_text() if mine.exists() else "") + "change\n")
        for path, text in (files or {}).items():
            (t / path).parent.mkdir(parents=True, exist_ok=True)
            (t / path).write_text(text)
        git_in(t, "add", "-A")
        git_in(t, "commit", "-q", "-m", "change")
        return self.head(t)

    def head(self, t):
        return subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], cwd=t, capture_output=True, text=True).stdout.strip()

    def built(self, f, t, rounds="1"):
        """Everything build needs except prove and the attack."""
        setline(f, "Builder", "Claude, Opus 5.5, xhigh")
        setline(f, "Rough version shown to the owner", "screenshot in team chat, 2026-12-22 11:00")
        setline(f, "Rollback tried", "2026-12-22, revert on staging, old list came back")
        setline(f, "Compared", "20 masked real orders through main and the branch: tags added, nothing else changed")
        add_rows(f, SLICE, ["1", "end to end: tag one row and see it", "pass", "AC1 log"])
        setline(f, "Round", rounds)

    def review(self, f, commit, reviewers=panel()[:1], findings=()):
        setline(f, "Commit reviewed", commit)
        setline(f, "Given to the reviewer", "request, plan, criteria, reference and commit, in a new session")
        setline(f, "Cases listed before the diff", "14 cases in the attacker's report, written before the diff")
        setline(f, "Tried and compared", "tagged 3 rows, wrong input, back, refresh; compared full size and cropped with the live list")
        add_rows(f, REV, *[list(r) for r in reviewers])
        if findings:
            add_rows(f, FIND, *[list(r) for r in findings])

    def second(self, f, t, vendor="Codex, gpt-6.3-astra"):
        """The second Maker's build: its own branch from main, blind to the first."""
        br = self.branch(t)
        s = t.parent / (t.name + "-second")
        git_in(self.repo(), "worktree", "add", "-q", "-b", br + "-second", str(s), "main")
        (s / "second.txt").write_text("the other build\n")
        git_in(s, "add", ".")
        git_in(s, "commit", "-q", "-m", "second build")
        setline(f, "Second build", f"{vendor}, {br}-second, {self.head(s)}")
        return s

    def safe(self, f, sha, verdict="safe"):
        setline(f, "Safety check", f"{verdict} at {sha}: rollback by revert in 2 minutes, backup at 10:00, order: code only, no migration, timing: after 22:00; "
                                   "DevOps, 2026-12-22 11:00")

    def ready_to_ship(self, f, points=5, undo="yes", safe=True):
        self.design(f, points=points, undo=undo, challenge=2 if points >= 8 or undo == "no" else 0)
        run(self.ws, "advance", "customer-portal", self.id(f))
        t = self.tree(f)
        sha = self.commit(t)
        run(self.ws, "prove", "customer-portal", self.id(f))
        self.built(f, t)
        if undo == "no":
            self.second(f, t)
        self.review(f, sha, reviewers=panel(undo) if undo == "no" else panel()[:1])
        out = run(self.ws, "advance", "customer-portal", self.id(f)).stdout
        self.assertIn("build -> ship", out)
        setline(f, "Pull request", f"https://github.com/example/customer-portal/pull/{number(self.id(f))}")
        if safe:
            self.safe(f, sha)
        return t

    def id(self, f):
        return re.search(r"CP-\d+", f.name).group()

    def merge(self, t, how="squash"):
        """Merge the item's branch into main in the main clone, as the product repo would."""
        br, r = self.branch(t), self.repo()
        if how == "squash":
            git_in(r, "merge", "-q", "--squash", br)
            git_in(r, "commit", "-q", "-m", f"{br} (squashed)")
        else:
            git_in(r, "merge", "-q", "--no-ff", "-m", f"Merge {br}", br)
        return self.head(r)

    def merged_safe(self, row, sha):
        """DevOps's safe at the merged commit, in the deploy row's own cell."""
        d = self.p / "deploys.md"
        cell = f" safe at {sha}: rollback by revert in 2 minutes, backup at 10:00, order: code only, timing: after 22:00; DevOps, 2026-12-22 11:00 |"
        d.write_text(re.sub(rf"^(\| {row} \|(?:[^|]*\|){{5}})[^|]*\|", lambda m: m.group(1) + cell, d.read_text(), count=1, flags=re.M))

    def can_deploy(self, row, live=None, ok=True):
        return run(self.ws, "can-deploy", "customer-portal", row, str(self.repo()), *([live] if live else []), ok=ok)

    def row(self, row, values=None, result="ok"):
        """Values seen and Result, filled by the agent that deploys; can-deploy checked it ten minutes before."""
        d = self.p / "deploys.md"
        values = values or f"1 order tagged, read {later(-1)}"
        checked = lambda c: f" {later(-10)} " if c.strip() else c
        d.write_text(re.sub(rf"^(\| {row} \|(?:[^|]*\|){{7}})([^|]*)\|.*$", lambda m: m.group(1) + checked(m.group(2)) + f"| {values} | {result} |",
                            d.read_text(), count=1, flags=re.M))

    def built_item(self, name="bulk-tags", points=5, undo="yes", schema="no", model="no", files=None, unclear="no"):
        f = self.item(name)
        self.design(f, points=points, undo=undo, schema=schema, model=model, challenge=2 if points >= 8 or undo == "no" else 0, unclear=unclear)
        if model == "yes":
            setline(f, "Evals", "v3, 40 of 40 pass")
        if schema == "yes":
            setline(f, "Old version wrote and no new data was lost", "2026-12-22, v1 wrote 3 rows, all new fields kept")
        run(self.ws, "advance", "customer-portal", self.id(f))
        t = self.tree(f)
        sha = self.commit(t, files=files)
        run(self.ws, "prove", "customer-portal", self.id(f), ok=False)
        self.built(f, t)
        if undo == "no" or unclear == "yes":
            self.second(f, t)
        self.review(f, sha, reviewers=panel(undo) if undo == "no" else panel()[:1])
        return f, t, sha

    def refused(self, need, item="CP-001"):
        r = run(self.ws, "advance", "customer-portal", item, ok=False)
        self.assertNotEqual(r.returncode, 0, need)
        self.assertIn(need, r.stdout)

    def shipped(self, f, t, row="D1", live=True):
        """Merged, checked by can-deploy, deployed and read: everything ship needs."""
        self.merge(t)
        self.can_deploy(row, self.live if live else None)
        self.row(row)
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 | yes |")
        setline(f, "Actual points", "5")
        setline(f, "Lesson", "none")

    def merge_rules(self, agents="yes", deploys="no", ci="pass"):
        setline(self.p / "overview.md", "Agents merge", agents)
        setline(self.p / "overview.md", "Merging deploys by itself", deploys)
        setline(self.p / "overview.md", "Repo URL", "https://github.com/example/customer-portal")
        (self.tmp / "ci.txt").write_text(ci)

    def release_off(self, stages="staging, production"):
        setline(self.p / "overview.md", "Release approval", OFF)
        setline(self.p / "overview.md", "Release stages", stages)


def number(i):
    return int(re.search(r"\d+$", i).group())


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

    def test_design_exit_needs_answers_criteria_values_marks_study_and_the_plan_approval(self):
        f = self.item()
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        for need in ("stays at design", "Points", "Can be undone", "Right answer unclear", "Schema changes", "Output comes from a model", "Studied first",
                     "Reference to compare with", "acceptance criteria", "expected real value", "Plan approved", "Bug fix test"):
            self.assertIn(need, r)
        self.assertNotIn("Summary posted", r)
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

    def test_the_plan_approval_is_the_owners_words_or_the_switch_off(self):
        f = self.item()
        self.design(f)
        for bad in ("", "yes", '"fine", Lan, 2026-12-22 10:00', "Khanh said fine, 2026-12-22", '"fine", Khanh', "off"):
            setline(f, "Plan approved", bad)
            self.refused("Plan approved")
        self.assertIn("CP-001: approve the plan", run(self.ws, "inbox").stdout)
        ov = self.p / "overview.md"
        setline(ov, "Plan approval", "off, the owner said so")
        self.refused("Plan approved")
        setline(ov, "Plan approval", OFF)
        self.assertNotIn("approve the plan", run(self.ws, "inbox").stdout)
        self.assertIn("design -> build", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        g = self.item("refund-cap")
        self.design(g, undo="no", challenge=2)
        setline(g, "Plan approved", "off")
        self.refused("it can't be undone", "CP-002")
        self.assertIn("CP-002: approve the plan", run(self.ws, "inbox").stdout)
        ov.write_text(ov.read_text() + "\n- Plan approval: ask\n")
        self.refused("Plan approved", "CP-001")

    def test_a_start_at_build_proves_nothing_before_the_plan_approval(self):
        f = self.item("fix-total", points=2, undo=True)
        t = self.tree(f)
        self.commit(t)
        self.design(f, points=2)
        setline(f, "Plan approved", "")
        self.assertIn("Plan approved", run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout)
        self.assertFalse((f.parent / "CP-001-proof").exists())
        setline(f, "Plan approved", APPROVED)
        run(self.ws, "prove", "customer-portal", "CP-001")

    def test_work_beyond_the_plan_needs_the_owners_words(self):
        f, t, sha = self.built_item()
        setline(f, "Beyond the plan", "also tags customers, not only orders")
        self.refused("Beyond the plan")
        self.assertIn("CP-001: approve the work beyond the plan", run(self.ws, "inbox").stdout)
        setline(f, "Beyond the plan", 'also tags customers: "yes, do customers too", Khanh, 2026-12-22 15:00')
        run(self.ws, "advance", "customer-portal", "CP-001")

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

    def test_build_exit_needs_grades_rollback_schema_evals_compare_and_cases(self):
        f = self.item()
        self.design(f, schema="yes", model="yes")
        run(self.ws, "advance", "customer-portal", "CP-001")
        t = self.tree(f)
        sha = self.commit(t)
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.review(f, sha)
        setline(f, "Cases listed before the diff", "")
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        for need in ("Builder", "Rough version shown", "Rollback tried", "slice", "Old version wrote", "Evals", "Round", "Compared", "Cases listed before the diff"):
            self.assertIn(need, r)
        self.built(f, t)
        setline(f, "Cases listed before the diff", "12 cases, written before the diff")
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

    def test_one_attacker_from_another_vendor_and_the_panel_only_when_it_cannot_be_undone(self):
        f, t, sha = self.built_item(points=8)
        fill(f, "| Codex, gpt-6.3-astra | yes |", "| Claude, Fable 5.2 | yes |")
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("other vendor", r)
        self.assertNotIn("panel", r)
        add_rows(f, REV, ["Codex, gpt-6.3-astra", "no"])
        self.refused("a reviewer says it can't be undone")
        fill(f, "| Codex, gpt-6.3-astra | no |", "| Codex, gpt-6.3-astra | yes |")
        self.assertIn("build -> ship", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        g, tg, sg = self.built_item("refund-cap", undo="no")
        g.write_text(re.sub(r"^\| Claude, (Fable 5.2|Opus 5.5) \| no \|\n", "", g.read_text(), flags=re.M))
        self.refused("panel of 3", "CP-002")

    def test_hits_are_serious_or_minor_and_each_comes_with_a_failing_test(self):
        f, t, old = self.built_item()
        add_rows(f, FIND, ["F1", "missing null check", "tags.ts:4", "yes", "tests/test_tags.py::test_null", old, old],
                 ["F2", "name", "tags.ts:9", "no", "tests/test_tags.py::test_name", old, ""],
                 ["F3", "race", "tags.ts:12", "", "tests/test_tags.py::test_race", old, ""],
                 ["F4", "label", "tags.ts:20", "no", "", old, ""])
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("F1: fixed on the commit it was found on", r)
        self.assertIn("F3: serious and not fixed", r)
        self.assertIn("F4: a hit comes with a failing test", r)
        self.assertNotIn("F2", r)
        new = self.commit(t)
        run(self.ws, "prove", "customer-portal", "CP-001")
        setline(f, "Commit reviewed", new)
        setline(f, "Round", "2")
        fill(f, f"| yes | tests/test_tags.py::test_null | {old} | {old} |", f"| yes | tests/test_tags.py::test_null | {old} | {new} |")
        fill(f, "| label | tags.ts:20 | no |  |", "| label | tags.ts:20 | no | unslop lint on tags.ts |")
        fill(f, "| race | tags.ts:12 |  |", "| race | tags.ts:12 | no |")
        self.refused("F3 was serious: only the attacker sets it")
        f.write_text(re.sub(r"^\| F3 \|.*\n", "", f.read_text(), flags=re.M))
        self.refused("F3 was serious")
        add_rows(f, FIND, ["F3", "race", "tags.ts:12", "yes", "tests/test_tags.py::test_race", old, new])
        self.assertIn("build -> ship", run(self.ws, "advance", "customer-portal", "CP-001").stdout)

    def test_a_serious_hit_open_after_round_2_waits_for_the_owner_even_with_both_switches_off(self):
        setline(self.p / "overview.md", "Plan approval", OFF)
        self.release_off()
        f, t, sha = self.built_item()
        setline(f, "Round", "2")
        add_rows(f, FIND, ["F1", "doubles rows for two addresses", "export.ts:8", "yes", "tests/test_export.py::test_two_addresses", sha, ""],
                 ["F2", "slow on 1,000 rows", "export.ts:30", "yes", "tests/test_export.py::test_big", sha, ""])
        self.refused("a serious hit is open after round 2: the owner decides")
        self.assertIn("CP-001: a serious hit is open after round 2: decide", run(self.ws, "inbox").stdout)
        setline(f, "Owner's call after round 2", "accept F1")
        self.refused("the owner decides")
        setline(f, "Owner's call after round 2", 'accept F1: "ship it, we fix it next week", Khanh, 2026-12-22 16:00')
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("F2: serious and not fixed", r)
        self.assertNotIn("F1: serious", r)
        setline(f, "Owner's call after round 2", 'fix more: "one more round", Khanh, 2026-12-22 16:00')
        self.refused("F1: serious and not fixed")
        fix = self.commit(t)
        run(self.ws, "prove", "customer-portal", "CP-001")
        setline(f, "Commit reviewed", fix)
        setline(f, "Round", "3")
        f.write_text(re.sub(rf"\| {sha} \|  \|$", f"| {sha} | {fix} |", f.read_text(), flags=re.M))
        self.assertIn("build -> ship", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        g, tg, sg = self.built_item("export-csv")
        setline(g, "Round", "4")
        setline(g, "Owner's call after round 2", 'fix more: "one more round", Khanh, 2026-12-22 16:00')
        self.refused("past 3 rounds", "CP-002")
        setline(g, "Owner's call after round 2", '"stop", Khanh, 2026-12-22 17:00')
        self.refused("run stop", "CP-002")
        setline(g, "Owner's call after round 2", 'cut the scope: "drop the PDF part", Khanh, 2026-12-22 17:00')
        self.refused("run send-back", "CP-002")

    def test_two_builds_when_it_cannot_be_undone_or_the_right_answer_is_unclear(self):
        f, t, sha = self.built_item(unclear="yes")
        s = t.parent / (t.name + "-second")
        second = self.branch(s)
        setline(f, "Second build", "")
        self.refused("Second build")
        setline(f, "Second build", f"Claude, Opus 5.5, {second}, {self.head(s)}")
        self.refused("another vendor than the builder")
        setline(f, "Second build", f"Codex, gpt-6.3-astra, {second}, 0123456789ab")
        self.refused("not in the worktree's repository")
        setline(f, "Second build", f"Codex, gpt-6.3-astra, {second}, {self.head(s)}")
        git_in(t, "merge", "-q", "--no-edit", second)
        self.refused("not blind to each other")
        git_in(t, "reset", "-q", "--hard", sha)
        git_in(self.repo(), "worktree", "remove", "--force", str(s))
        git_in(t, "checkout", "-q", second)
        self.assertIn("second build's branch", run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout)
        git_in(t, "checkout", "-q", "feat/CP-001-bulk-tags")
        self.assertIn("build -> ship", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        self.merge_rules()
        setline(f, "Pull request", "https://github.com/example/customer-portal/pull/1")
        git_in(t, "checkout", "-q", second)
        self.assertIn("second build's branch", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)

    def test_compare_explains_every_difference(self):
        f, t, sha = self.built_item()
        setline(f, "Compared", "")
        self.refused("Compared")
        setline(f, "Compared", "20 masked real orders through main and the branch")
        add_rows(f, DIFF, ["tag order", "new", "", ""], ["empty list text", "new", "intended", ""], ["total row", "new", "fixed", "pending"])
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        for d in ("tag order", "empty list text", "total row"):
            self.assertIn(f"difference '{d}': unexplained", r)
        fix = self.commit(t)
        f.write_text(f.read_text().replace("| tag order | new |  |  |", "| tag order | new | intended | plan: newest tag first |")
                     .replace("| intended |  |", "| intended | owner answer: say 'No orders yet' |").replace("| fixed | pending |", f"| fixed | {fix} |"))
        run(self.ws, "prove", "customer-portal", "CP-001")
        setline(f, "Commit reviewed", fix)
        setline(f, "Round", "2")
        run(self.ws, "advance", "customer-portal", "CP-001")
        g, tg, sg = self.built_item("new-report", unclear="yes")
        setline(g, "Compared", "nothing to compare: there is no old version of this report, it is new")
        self.refused("two builds always compare", "CP-002")
        h, th, sh = self.built_item("other-report")
        setline(h, "Compared", "nothing to compare")
        self.refused("no old version and the reason", "CP-003")
        setline(h, "Compared", "nothing to compare: one build and no old version, the report page is new")
        self.assertIn("build -> ship", run(self.ws, "advance", "customer-portal", "CP-003").stdout)

    def test_a_bug_fix_test_fails_on_the_commit_before_the_fix(self):
        f = self.item("fix-total", points=2, undo=True)
        t = self.tree(f)
        self.design(f, points=2)
        cmd = f'"{sys.executable}" -I tests/test_bug.py'
        git_in(t, "checkout", "-q", "-b", "fix/CP-001-fix-total")
        sha = self.commit(t, files={"tests/test_bug.py": BUG, "fixed.txt": "x"})
        self.assertIn("is a fix", run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout)
        setline(f, "Bug fix test", cmd)
        out = run(self.ws, "prove", "customer-portal", "CP-001").stdout
        self.assertIn("failed on the commit before the fix", out)
        log = (f.parent / "CP-001-proof" / "bug-fix-test.log").read_text()
        self.assertIn(f"Commit: {sha}", log)
        self.assertIn(f"Commit before the fix: {self.live}", log)
        self.assertIn("Exit code before the fix: 1", log)
        self.assertNotIn("spiral-bug-", subprocess.run(["git", "worktree", "list"], cwd=t, capture_output=True, text=True).stdout)
        self.built(f, t)
        self.review(f, sha)
        self.refused("Failed because of the bug")
        setline(f, "Failed because of the bug", "no, it failed on an import")
        self.refused("Failed because of the bug")
        setline(f, "Failed because of the bug", "yes, the total was 0 before the fix (Codex, round 1)")
        self.assertIn("build -> ship", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        g = self.item("fix-label", points=1, undo=True)
        tg = self.tree(g)
        self.design(g, points=1)
        setline(g, "Bug fix test", cmd)
        self.commit(tg, files={"tests/test_bug.py": BUG})
        (self.repo() / "fixed.txt").write_text("already there")
        git_in(self.repo(), "add", ".")
        git_in(self.repo(), "commit", "-q", "-m", "fixed before")
        git_in(tg, "rebase", "-q", "main")
        r = run(self.ws, "prove", "customer-portal", "CP-002", ok=False).stdout
        self.assertIn("did not fail on the commit before the fix", r)
        self.assertNotIn("spiral-bug-", subprocess.run(["git", "worktree", "list"], cwd=tg, capture_output=True, text=True).stdout)

    def test_prove_runs_the_check_command_and_refuses_on_failure(self):
        f = self.item()
        self.design(f)
        run(self.ws, "advance", "customer-portal", "CP-001")
        t = self.tree(f)
        setline(self.p / "overview.md", "Check command", "")
        self.commit(t)
        self.assertIn("Check command", run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout)
        setline(self.p / "overview.md", "Check command", f'"{sys.executable}" -I check.py')
        sha = self.commit(t, files={"checkfail.txt": "lint"})
        self.assertIn("check command failed", run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout)
        self.assertIn("Exit code: 1", (f.parent / "CP-001-proof" / "check.log").read_text())
        self.built(f, t)
        self.review(f, sha)
        self.refused("check command")
        git_in(t, "rm", "-q", "checkfail.txt")
        sha = self.commit(t)
        run(self.ws, "prove", "customer-portal", "CP-001")
        setline(f, "Commit reviewed", sha)
        setline(f, "Round", "2")
        self.assertIn("build -> ship", run(self.ws, "advance", "customer-portal", "CP-001").stdout)

    def test_prove_keeps_what_others_wrote_while_it_ran(self):
        f = self.item()
        self.design(f)
        run(self.ws, "advance", "customer-portal", "CP-001")
        t = self.tree(f)
        sep = "|-----|------|-------|-------|--------|-------|"
        hook = (f"\nimport pathlib\np = pathlib.Path(r'{f}')\nx = p.read_text()\n"
                f"p.write_text(x.replace('{sep}', '{sep}\\n| 1 | bridge | Codex | gpt-6.3-astra | high | 3 |', 1)) if 'bridge' not in x else None\n")
        self.commit(t, files={"accept.py": ACCEPT.replace("sys.exit(", hook + "sys.exit(", 1)})
        run(self.ws, "prove", "customer-portal", "CP-001")
        text = f.read_text()
        self.assertIn("| 1 | bridge | Codex | gpt-6.3-astra | high | 3 |", text)
        self.assertRegex(text, r"\| AC2 \| Given tags[^\n]*\| pass \|")

    def test_small_item_needs_the_design_checks_the_plan_and_its_approval_at_build_but_no_rough_version(self):
        f = self.item("fix-total", points=2, undo=True)
        t = self.tree(f)
        sha = self.commit(t)
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("acceptance criteria", r)
        self.assertIn("Plan approved", r)
        self.design(f, points=2)
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.built(f, t)
        setline(f, "Rough version shown to the owner", "")
        self.review(f, sha)
        setline(f, "Sharpened request", "")
        self.refused("Sharpened request and plan")
        setline(f, "Sharpened request", "Fix the order total for orders with a discount.")
        self.assertIn("build -> ship", run(self.ws, "advance", "customer-portal", "CP-001").stdout)

    def test_small_item_that_turns_out_it_cannot_be_undone_needs_the_challenge_two_builds_and_the_panel_and_can_go_back_to_design(self):
        f = self.item("refund-cap", points=2, undo=True)
        t = self.tree(f)
        sha = self.commit(t)
        self.design(f, points=2, undo="no")
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.built(f, t)
        self.review(f, sha)
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        for need in ("challenge", "Second build", "panel of 3"):
            self.assertIn(need, r)
        self.assertIn("build -> design", run(self.ws, "send-back", "customer-portal", "CP-001", "Bridge", "it", "moves", "money").stdout)
        text = f.read_text()
        self.assertIn("- Stage: design", text)
        self.assertRegex(text, r"- Sent back: build -> design, Bridge, \d{4}-\d\d-\d\d: it moves money")
        self.assertRegex(text, r"- Plan approved \([^)]*\):\n")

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


class SendBack(ItemHelpers, Base):
    def test_send_back_from_ship_before_a_deploy_and_from_build_clears_the_proof(self):
        f = self.item()
        self.ready_to_ship(f)
        self.assertIn("who and why", run(self.ws, "send-back", "customer-portal", "CP-001", "Bridge", ok=False).stdout)
        run(self.ws, "go", "customer-portal", "Khanh", "CP-001")
        self.assertIn("D1 waits to deploy CP-001", run(self.ws, "send-back", "customer-portal", "CP-001", "Bridge", "a", "fix", ok=False).stdout)
        self.row("D1", values="none", result="not deployed")
        self.assertIn("ship -> build", run(self.ws, "send-back", "customer-portal", "CP-001", "DevOps", "backup", "missing").stdout)
        text = f.read_text()
        self.assertIn("| AC2 | Given tags, When the API is called, Then it returns them | output | CP-001-proof/AC2.log |  |  |", text)
        self.assertNotIn("| Codex, gpt-6.3-astra | yes |", text)
        for label in ("Commit reviewed", "Cases listed before the diff", "Compared", "Safety check", "Round", "Secret scan"):
            self.assertRegex(text, rf"- {label}[^:\n]*:\n")
        self.assertIn(APPROVED, text)
        self.assertRegex(text, r"- Sent back: ship -> build, DevOps, \d{4}-\d\d-\d\d: backup missing")
        self.refused("no passing run")
        self.assertIn("build -> design", run(self.ws, "send-back", "customer-portal", "CP-001", "Bridge", "new", "plan").stdout)
        self.assertRegex(f.read_text(), r"- Plan approved \([^)]*\):\n")
        self.assertIn("send-back works at build and ship", run(self.ws, "send-back", "customer-portal", "CP-001", "Bridge", "x", ok=False).stdout)
        g = self.item("other-tags")
        tg = self.ready_to_ship(g)
        run(self.ws, "go", "customer-portal", "Khanh", "CP-002")
        self.shipped(g, tg, "D2")
        self.assertIn("deployed in D2: roll it back instead", run(self.ws, "send-back", "customer-portal", "CP-002", "Bridge", "x", ok=False).stdout)

    def test_devops_not_safe_sends_the_item_back_to_build(self):
        f = self.item()
        t = self.ready_to_ship(f, safe=False)
        sha = self.head(t)
        self.assertIn("CP-001 not covered: no safety check", run(self.ws, "go", "customer-portal", "Khanh", "CP-001", ok=False).stdout)
        self.assertNotIn("say go", run(self.ws, "inbox").stdout)
        self.safe(f, "0123456789ab")
        self.assertIn("CP-001 not covered: no safety check", run(self.ws, "go", "customer-portal", "Khanh", "CP-001", ok=False).stdout)
        self.safe(f, sha, verdict="not safe")
        out = run(self.ws, "advance", "customer-portal", "CP-001").stdout
        self.assertIn("ship -> build", out)
        self.assertIn("not safe", out)
        self.assertIn("- Stage: build", f.read_text())
        self.assertRegex(f.read_text(), r"- Safety check \([^)]*\):\n")

    def test_a_serious_hit_after_round_2_goes_back_to_design_only_on_the_owners_cut(self):
        f, t, sha = self.built_item()
        setline(f, "Round", "2")
        add_rows(f, FIND, ["F1", "doubles rows", "export.ts:8", "yes", "tests/test_export.py::test_two", sha, ""])
        self.assertIn("the owner decides first", run(self.ws, "send-back", "customer-portal", "CP-001", "Bridge", "redo", ok=False).stdout)
        setline(f, "Owner's call after round 2", 'cut the scope: "drop the PDF part", Khanh, 2026-12-22 17:00')
        self.assertIn("build -> design", run(self.ws, "send-back", "customer-portal", "CP-001", "Bridge", "owner", "cut", "the", "scope").stdout)
        self.assertNotIn("| F1 |", f.read_text())


class Ship(ItemHelpers, Base):
    def test_inbox_names_items_that_cannot_be_undone_when_only_they_wait(self):
        self.ready_to_ship(self.item("refund-cap"), undo="no")
        self.assertIn("customer-portal: say go to deploy naming each, as they can't be undone: CP-001", run(self.ws, "inbox").stdout)

    def test_go_names_the_items_and_their_commits_and_items_that_cannot_be_undone(self):
        a = self.item("bulk-tags")
        ta = self.ready_to_ship(a)
        b = self.item("refund-cap")
        tb = self.ready_to_ship(b, undo="no")
        inbox = run(self.ws, "inbox").stdout
        self.assertIn("customer-portal: say go to deploy CP-001; can't be undone, name each in the go: CP-002  (products/customer-portal/deploys.md)", inbox)
        self.assertEqual(inbox.count("say go"), 1)
        self.assertIn("product owner", run(self.ws, "go", "customer-portal", "Lan", ok=False).stdout)
        self.assertIn("CP-009", run(self.ws, "go", "customer-portal", "Khanh", "CP-009", ok=False).stdout)
        self.assertIn("D1", run(self.ws, "go", "customer-portal", "Khanh", "CP-001").stdout)
        rows = (self.p / "deploys.md").read_text()
        self.assertRegex(rows, rf"\| D1 \| production \| Khanh \| \d{{4}}-\d\d-\d\d \d\d:\d\d \| CP-001 {self.head(ta)} \|  \|")
        self.assertNotIn("CP-002", rows)
        self.assertIn("CP-002", run(self.ws, "inbox").stdout)
        self.assertNotIn("CP-001", run(self.ws, "inbox").stdout)
        self.assertIn("CP-001 is not waiting for a go", run(self.ws, "go", "customer-portal", "Khanh", "CP-001", ok=False).stdout)
        run(self.ws, "go", "customer-portal", "Khanh", "CP-002")
        self.assertRegex((self.p / "deploys.md").read_text(), rf"\| D2 \| production \| Khanh \| [^|]+ \| CP-002 {self.head(tb)} \| CP-002 \|")
        run(self.ws, "check")

    def test_ship_exit_needs_the_checked_deploy_values_points_and_lesson(self):
        f = self.item()
        t = self.ready_to_ship(f)
        self.refused("no go yet")
        run(self.ws, "go", "customer-portal", "Khanh", "CP-001")
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        for need in ("D1", "Commit", "Checked at", "Seen after deploy", "Actual points", "Lesson"):
            self.assertIn(need, r)
        self.merge(t)
        self.can_deploy("D1", self.live)
        self.row("D1", values="1 order tagged")
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 on 2026-12-23 | yes |")
        setline(f, "Actual points", "5")
        setline(f, "Lesson", "none")
        self.refused("Values seen needs the time they were read")
        self.row("D1", values="1 order tagged, read 2020-01-01 10:00")
        self.refused("Values seen needs the time they were read")
        self.row("D1")
        self.assertIn("ship -> done", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        run(self.ws, "board")
        self.assertNotIn("CP-001", (self.p / "backlog.md").read_text())

    def test_a_release_carries_exactly_the_approved_items(self):
        a, b, c = self.item("bulk-tags"), self.item("other-tags"), self.item("stray")
        ta, tb = self.ready_to_ship(a), self.ready_to_ship(b)
        tc = self.ready_to_ship(c, safe=False)
        out = run(self.ws, "go", "customer-portal", "Khanh", "CP-001", "CP-002", "CP-003", ok=False).stdout
        self.assertIn("CP-003 not covered: no safety check from DevOps on its commit", out)
        self.assertNotIn("| D1 |", (self.p / "deploys.md").read_text() if (self.p / "deploys.md").exists() else "")
        run(self.ws, "go", "customer-portal", "Khanh", "CP-001", "CP-002")
        self.assertIn("no earlier deploy at production", self.can_deploy("D1", ok=False).stdout)
        self.merge(ta)
        self.assertIn("differs from the approved items", self.can_deploy("D1", self.live, ok=False).stdout)
        self.merge(tb, how="merge")
        self.merge(tc)
        self.assertIn("holds changes from outside the approved items", self.can_deploy("D1", self.live, ok=False).stdout)
        git_in(self.repo(), "revert", "--no-edit", "HEAD")
        (self.repo() / "notes.txt").write_text("not in any item")
        git_in(self.repo(), "add", ".")
        git_in(self.repo(), "commit", "-q", "-m", "a stray file")
        self.assertIn("holds changes from outside the approved items", self.can_deploy("D1", self.live, ok=False).stdout)
        git_in(self.repo(), "reset", "-q", "--hard", "HEAD~1")
        self.merged_safe("D1", self.head(self.repo()))
        self.assertIn("yes: deploy", self.can_deploy("D1", self.live).stdout)
        self.assertRegex((self.p / "deploys.md").read_text(), rf"\| D1 \|[^\n]*\| {self.head(self.repo())} \| \d{{4}}-\d\d-\d\d \d\d:\d\d \|")
        a2 = self.item("next-tags")
        t2 = self.ready_to_ship(a2)
        self.row("D1")
        run(self.ws, "go", "customer-portal", "Khanh", self.id(a2))
        self.merge(t2)
        (self.repo() / "notes.txt").write_text("left over")
        self.assertIn("uncommitted", self.can_deploy("D2", ok=False).stdout)
        (self.repo() / "notes.txt").unlink()
        self.assertIn("yes: deploy", self.can_deploy("D2").stdout)

    def test_can_deploy_runs_the_check_command_on_the_merged_commit_and_needs_devops_safe(self):
        a, b = self.item("one-clash"), self.item("two-clash")
        ta, tb = self.ready_to_ship(a), self.ready_to_ship(b)
        run(self.ws, "go", "customer-portal", "Khanh", "CP-001", "CP-002")
        self.merge(ta)
        self.merge(tb)
        r = self.can_deploy("D1", self.live, ok=False).stdout
        self.assertIn("the check command failed", r)
        self.assertNotIn("outside the approved items", r)
        setline(a, "Safety check", "")
        self.assertIn("CP-001: DevOps has not said safe", self.can_deploy("D1", self.live, ok=False).stdout)

    def test_production_waits_until_every_staging_value_is_as_expected(self):
        setline(self.p / "overview.md", "Release stages", "staging, production")
        f = self.item()
        t = self.ready_to_ship(f)
        run(self.ws, "go", "customer-portal", "Khanh", "staging", "CP-001")
        self.merge(t)
        self.can_deploy("D1", self.live)
        self.row("D1")
        self.assertIn("D1 (staging) is not complete", self.can_deploy("D2", self.live, ok=False).stdout)
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 | no |")
        self.assertIn("D1 (staging) is not complete", self.can_deploy("D2", self.live, ok=False).stdout)
        fill(f, "| at least 1 | 4 | no |", "| at least 1 | 4 | yes |")
        self.can_deploy("D2", self.live)

    def test_one_release_approval_covers_staging_then_production(self):
        setline(self.p / "overview.md", "Release stages", "staging, production")
        f = self.item()
        t = self.ready_to_ship(f)
        self.assertIn("name the stage", run(self.ws, "go", "customer-portal", "Khanh", ok=False).stdout)
        self.assertIn("production: not before staging", run(self.ws, "go", "customer-portal", "Khanh", "production", ok=False).stdout)
        out = run(self.ws, "go", "customer-portal", "Khanh", "staging", "CP-001").stdout
        self.assertIn("D1", out)
        self.assertIn("D2", out)
        rows = (self.p / "deploys.md").read_text()
        self.assertIn("| D1 | staging | Khanh |", rows)
        self.assertIn("| D2 | production | Khanh |", rows)
        self.assertNotIn("say go", run(self.ws, "inbox").stdout)
        self.merge(t)
        self.assertIn("D1 (staging) is not complete", self.can_deploy("D2", self.live, ok=False).stdout)
        self.can_deploy("D1", self.live)
        self.row("D1")
        fill(f, "| at least 1 |  |  |", "| at least 1 | 0 | no |")
        self.assertIn("D1 (staging) is not complete", self.can_deploy("D2", self.live, ok=False).stdout)
        fill(f, "| at least 1 | 0 | no |", "| at least 1 | 4 | yes |")
        (self.repo() / "notes.txt").write_text("x")
        git_in(self.repo(), "add", ".")
        git_in(self.repo(), "commit", "-q", "-m", "later")
        self.assertIn("production gets the build that passed staging", self.can_deploy("D2", self.live, ok=False).stdout)
        git_in(self.repo(), "reset", "-q", "--hard", "HEAD~1")
        self.can_deploy("D2", self.live)
        self.row("D2")
        fill(f, "| at least 1 |  |  |", "| at least 1 | 5 | yes |")
        setline(f, "Actual points", "5")
        setline(f, "Lesson", "none")
        self.assertIn("ship -> done", run(self.ws, "advance", "customer-portal", "CP-001").stdout)

    def test_other_stage_lists_keep_one_approval_per_stage(self):
        for n, stages in enumerate(("team, everyone", "staging, canary, production")):
            setline(self.p / "overview.md", "Release stages", stages)
            self.ready_to_ship(self.item(f"tags-{n}"))
            run(self.ws, "go", "customer-portal", "Khanh", stages.split(", ")[0], f"CP-00{n + 1}")
            self.assertEqual(len(re.findall(r"^\| D\d+ \|", (self.p / "deploys.md").read_text(), re.M)), n + 1, stages)

    def test_rollback_returns_the_item_to_build_and_clears_its_review_approvals_evals_and_values(self):
        f = self.item()
        t = self.ready_to_ship(f)
        setline(f, "Evals", "v3, 40 of 40 pass")
        run(self.ws, "go", "customer-portal", "Khanh", "CP-001")
        self.merge(t)
        self.can_deploy("D1", self.live)
        fill(f, "| at least 1 |  |  |", "| at least 1 | 0 | no |")
        self.row("D1", values=f"0 orders tagged, read {later()}", result=f"rolled back {later(3)}")
        self.assertIn("ship -> build", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        text = f.read_text()
        self.assertIn("- Stage: build", text)
        self.assertNotIn("| Codex, gpt-6.3-astra | yes |", text)
        self.assertRegex(text, r"- Evals \([^)]*\):\n")
        self.assertIn("| at least 1 |  |  |", text)
        self.assertRegex(text, r"- Safety check \([^)]*\):\n")
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("rolled back in D1", r)
        self.assertIn("Lesson", r)
        sha = self.commit(t, files={"tests/test_zero.py": "def test_zero_tagged():\n    pass\n"})
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.review(f, sha)
        setline(f, "Round", "1")
        setline(f, "Compared", "20 masked real orders again: the zero case now tags")
        setline(f, "Lesson", "tests/test_zero.py::test_zero_tagged")
        self.assertIn("build -> ship", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        self.safe(f, sha)
        self.assertIn("say go to deploy CP-001", run(self.ws, "inbox").stdout)

    def test_not_deployed_closes_the_row_and_the_items_get_a_new_go(self):
        setline(self.p / "overview.md", "Release stages", "staging, production")
        f = self.item()
        t = self.ready_to_ship(f)
        run(self.ws, "go", "customer-portal", "Khanh", "staging", "CP-001")
        self.row("D1", values="none", result="not deployed: the host was down")
        run(self.ws, "check")
        self.assertIn("D1 is closed", self.can_deploy("D1", self.live, ok=False).stdout)
        self.assertIn("was cancelled", self.can_deploy("D2", self.live, ok=False).stdout)
        self.assertIn("say go to deploy (staging) CP-001", run(self.ws, "inbox").stdout)
        self.assertIn("D3", run(self.ws, "go", "customer-portal", "Khanh", "staging", "CP-001").stdout)
        self.merge(t)
        self.can_deploy("D3", self.live)
        self.row("D3")
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 | yes |")
        self.can_deploy("D4", self.live)
        self.row("D4")
        fill(f, "| at least 1 |  |  |", "| at least 1 | 5 | yes |")
        setline(f, "Actual points", "5")
        setline(f, "Lesson", "none")
        self.assertIn("ship -> done", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        d = self.p / "deploys.md"
        d.write_text(d.read_text().replace("not deployed: the host was down", "maybe"))
        self.assertIn("Result must be ok, rolled back or not deployed", run(self.ws, "check", ok=False).stdout)

    def test_release_stages_in_prose_or_production_first_are_refused_not_ignored(self):
        setline(self.p / "overview.md", "Release stages", "stage 1 team, then stage 4 everyone. Money changes also go through stage 2.")
        self.ready_to_ship(self.item())
        self.assertIn("Release stages", run(self.ws, "go", "customer-portal", "Khanh", ok=False).stdout)
        setline(self.p / "overview.md", "Release stages", "production, staging")
        self.assertIn("staging comes before production", run(self.ws, "go", "customer-portal", "Khanh", "staging", ok=False).stdout)


class Switches(ItemHelpers, Base):
    def test_release_approval_off_needs_the_owners_words_a_check_command_staging_and_nothing_that_asks(self):
        self.ready_to_ship(self.item())
        ov = self.p / "overview.md"
        self.assertIn("Release approval is ask", run(self.ws, "go", "customer-portal", "off", ok=False).stdout)
        setline(ov, "Release stages", "staging, production")
        for bad in ("off", "off, Khanh, 2026-12-20", 'off: "no need", Lan, 2026-12-20'):
            setline(ov, "Release approval", bad)
            self.assertIn("Release approval is ask", run(self.ws, "go", "customer-portal", "off", "staging", ok=False).stdout)
        setline(ov, "Release approval", OFF)
        setline(ov, "Release stages", "production")
        self.assertIn("no staging stage", run(self.ws, "go", "customer-portal", "off", ok=False).stdout)
        setline(ov, "Release stages", "staging, production")
        setline(ov, "Check command", "")
        self.assertIn("no Check command", run(self.ws, "go", "customer-portal", "off", "staging", ok=False).stdout)
        setline(ov, "Check command", f'"{sys.executable}" -I check.py')
        setline(ov, "What needs a person's sign-off", "releasing to production")
        self.assertIn("names releasing or deploying", run(self.ws, "go", "customer-portal", "off", "staging", ok=False).stdout)
        self.assertIn("say go", run(self.ws, "inbox").stdout)
        setline(ov, "What needs a person's sign-off", "spending money")
        self.assertNotIn("say go", run(self.ws, "inbox").stdout)
        self.assertIn("D1", run(self.ws, "go", "customer-portal", "off", "staging").stdout)
        self.assertIn("| D1 | staging | off |", (self.p / "deploys.md").read_text())
        self.assertIn("| D2 | production | off |", (self.p / "deploys.md").read_text())
        self.assertIn("only items that can be undone", run(self.ws, "go", "customer-portal", "off", "staging", "CP-001", ok=False).stdout)

    def test_with_release_approval_off_the_owner_is_still_asked_for_what_always_asks(self):
        self.release_off()
        setline(self.p / "overview.md", "Effort budget per item", "1")
        a, b, c, d = self.item("refund-cap"), self.item("over-budget"), self.item("beyond"), self.item("question")
        self.ready_to_ship(a, undo="no")
        for g in (b, c, d):
            self.ready_to_ship(g)
        add_rows(b, "## Effort log", ["1", "build", "Claude", "Opus 5.5", "high", "3"])
        setline(b, "Over budget?", "yes, Khanh, 2026-12-22")
        setline(c, "Beyond the plan", 'also customers: "yes", Khanh, 2026-12-22 15:00')
        add_rows(d, Q, ["Net or gross?", ""])
        r = run(self.ws, "go", "customer-portal", "off", "staging", ok=False).stdout
        for why in ("CP-001 not covered: it can't be undone", "CP-002 not covered: the effort budget is over",
                    "CP-003 not covered: the work goes beyond the plan", "CP-004 not covered: an owner question is open"):
            self.assertIn(why, r)
        inbox = run(self.ws, "inbox").stdout
        self.assertIn("say go", inbox)
        for i in ("CP-001", "CP-002", "CP-003", "CP-004"):
            self.assertIn(i, inbox)

    def test_an_accepted_serious_hit_needs_the_owners_go_even_with_release_approval_off(self):
        self.release_off()
        f = self.item()
        self.ready_to_ship(f)
        add_rows(f, FIND, ["F1", "doubles rows", "export.ts:8", "yes", "tests/test_export.py::test_two", "abc1234", ""])
        setline(f, "Round", "2")
        setline(f, "Owner's call after round 2", 'accept F1: "ship it", Khanh, 2026-12-22 16:00')
        self.assertIn("CP-001 not covered: a serious hit was accepted", run(self.ws, "go", "customer-portal", "off", "staging", ok=False).stdout)
        self.assertIn("say go to deploy (staging) CP-001", run(self.ws, "inbox").stdout)

    def test_a_rollback_or_incident_turns_release_approval_back_on_and_cancels_waiting_deploys(self):
        self.release_off()
        f = self.item()
        t = self.ready_to_ship(f)
        run(self.ws, "go", "customer-portal", "off", "staging")
        run(self.ws, "new-incident", "customer-portal", "login-loop")
        inc = first(self.p / "incidents")
        self.merge(t)
        self.assertIn("D1 was cancelled by incident CP-INC-001", self.can_deploy("D1", self.live, ok=False).stdout)
        self.assertIn("incident CP-INC-001", run(self.ws, "go", "customer-portal", "off", "staging", ok=False).stdout)
        self.assertIn("say go to deploy (staging) CP-001", run(self.ws, "inbox").stdout)
        setline(inc, "Status", "closed")
        setline(inc, "Reproduced", "tests/test_login.py::test_loop")
        self.assertIn("came after release approval was turned off", run(self.ws, "go", "customer-portal", "off", "staging", ok=False).stdout)
        self.row("D1", values="none", result="not deployed, cancelled by the incident")
        self.row("D2", values="none", result="not deployed, cancelled by the incident")
        setline(inc, "Lead", f"Khanh            Declared at: {later(-10)}")
        setline(self.p / "overview.md", "Release approval", f'off: "turn it off again", Khanh, {later(-5)}')
        self.assertIn("D3", run(self.ws, "go", "customer-portal", "off", "staging").stdout)
        self.can_deploy("D3", self.live)
        self.row("D3", values=f"0 orders tagged, read {later(6)}", result=f"rolled back {later(7)}")
        self.assertIn("rollback in D3", run(self.ws, "go", "customer-portal", "off", "staging", ok=False).stdout)

    def test_a_switch_line_said_twice_is_unclear_so_it_asks(self):
        ov = self.p / "overview.md"
        self.release_off()
        ov.write_text(ov.read_text() + "\n- Release approval: ask\n")
        self.ready_to_ship(self.item())
        self.assertIn("Release approval is ask", run(self.ws, "go", "customer-portal", "off", "staging", ok=False).stdout)


class CanMerge(ItemHelpers, Base):
    def test_agents_merge_only_what_the_overview_allows_with_the_check_command_and_green_ci(self):
        f = self.item()
        self.ready_to_ship(f)
        r = run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("Agents merge", r)
        self.assertIn("Merging deploys by itself", r)
        self.merge_rules(deploys="yes")
        self.assertIn("deploys", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)
        self.merge_rules(ci="fail")
        self.assertIn("CI", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)
        (self.tmp / "ci.txt").unlink()
        self.assertIn("CI", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)
        self.merge_rules()
        setline(f, "Pull request", "")
        self.assertIn("Pull request", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)
        setline(f, "Pull request", "https://github.com/example/customer-portal/pull/1")
        self.assertIn("yes: agents may merge CP-001", run(self.ws, "can-merge", "customer-portal", "CP-001").stdout)
        setline(self.p / "overview.md", "What agents may do alone", "open PRs (never merge)")
        r = run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("overview.md:", r)
        self.assertIn("a person merges", r)
        setline(self.p / "overview.md", "What agents may do alone", "open PRs")
        setline(self.p / "overview.md", "Acceptance test command", "")
        self.assertIn("Acceptance test command", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)
        setline(self.p / "overview.md", "Acceptance test command", f'"{sys.executable}" -I accept.py')
        setline(self.p / "overview.md", "Check command", "")
        self.assertIn("Check command", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)

    def test_refused_before_ship_and_when_the_build_checks_fail(self):
        self.merge_rules()
        f = self.item()
        self.assertIn("at design", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)
        t = self.ready_to_ship(f)
        self.commit(t)
        self.assertIn("run prove again", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)

    def test_an_item_that_cannot_be_undone_merges_only_after_the_approval_names_it(self):
        self.merge_rules()
        f = self.item("refund-cap")
        self.ready_to_ship(f, undo="no")
        self.assertIn("name it in a go", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)
        self.ready_to_ship(self.item("bulk-tags"))
        run(self.ws, "go", "customer-portal", "Khanh", "CP-002")
        self.assertIn("name it in a go", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)
        run(self.ws, "go", "customer-portal", "Khanh", "CP-001")
        self.assertIn("yes: agents may merge CP-001", run(self.ws, "can-merge", "customer-portal", "CP-001").stdout)
        setline(self.p / "overview.md", "What needs a person's sign-off", "merging")
        self.assertIn("a person merges", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)

    def test_a_deleted_obsolete_test_with_the_reviewers_yes_does_not_block(self):
        self.merge_rules()
        f = self.item()
        self.design(f)
        run(self.ws, "advance", "customer-portal", "CP-001")
        t = self.tree(f)
        git_in(t, "rm", "-q", "tests/test_tags.py")
        sha = self.commit(t)
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.assertIn("| tests/test_tags.py |  |  | deleted |", f.read_text())
        self.built(f, t)
        self.review(f, sha)
        self.refused("tests/test_tags.py")
        fill(f, "| tests/test_tags.py |  |  | deleted |", "| tests/test_tags.py | the old list it tested is gone | yes | deleted |")
        run(self.ws, "advance", "customer-portal", "CP-001")
        setline(f, "Pull request", "https://github.com/example/customer-portal/pull/1")
        self.assertIn("yes: agents may merge CP-001", run(self.ws, "can-merge", "customer-portal", "CP-001").stdout)

    def test_a_rollback_or_incident_without_its_failing_case_blocks_merges(self):
        self.merge_rules()
        a = self.item("bulk-tags")
        t = self.ready_to_ship(a)
        run(self.ws, "go", "customer-portal", "Khanh", "CP-001")
        self.merge(t)
        self.can_deploy("D1", self.live)
        self.row("D1", values=f"0, read {later()}", result=f"rolled back {later(3)}")
        run(self.ws, "advance", "customer-portal", "CP-001")
        self.ready_to_ship(self.item("other-tags"))
        self.assertIn("CP-001 was rolled back in D1", run(self.ws, "can-merge", "customer-portal", "CP-002", ok=False).stdout)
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


class Brief(ItemHelpers, Base):
    def brief(self, *args, ok=True):
        r = subprocess.run([sys.executable, "-I", str(self.ws / "tools" / "spiral.py"), "brief", *args], cwd=self.tmp, capture_output=True, text=True)
        if ok and r.returncode:
            raise AssertionError(f"brief {args}: {r.stdout}{r.stderr}")
        return r.stdout

    def test_each_role_gets_its_rules_and_the_facts_with_full_paths_from_any_folder(self):
        self.assertIn("bridge | scout | maker | attacker | devops", self.brief("chef", ok=False))
        for role, heading in (("bridge", "### Bridge"), ("scout", "### Scout"), ("devops", "### DevOps")):
            out = self.brief(role, "customer-portal")
            self.assertIn(heading, out)
            self.assertIn(str((self.p / "overview.md").resolve()), out)
        f, t, sha = self.built_item()
        maker = self.brief("maker", "customer-portal", "CP-001")
        self.assertIn("### Maker", maker)
        for fact in (f, t, f.parent / "CP-001-proof"):
            self.assertIn(str(fact.resolve()), maker)
        self.assertIn(str(f.resolve()), self.brief("bridge", "customer-portal", "CP-001"))

    def test_the_attacker_gets_the_request_criteria_and_commit_and_never_the_makers_notes_or_paths(self):
        f, t, sha = self.built_item(model="yes")
        setline(f, "Builder", "Claude, Opus 5.5, xhigh; notes: the tricky part is the cache")
        setline(f, "Compared", "SECRET-COMPARE-NOTE")
        fill(f, "| end to end: tag one row and see it | pass | AC1 log |", "| end to end: tag one row and see it | pass | SLICE-OUTPUT-NOTE |")
        setline(self.p / "overview.md", "Has a UI", "yes")
        out = self.brief("attacker", "customer-portal", "CP-001")
        self.assertIn("### Attacker", out)
        for fact in ("Let support staff tag orders in bulk.", "Support staff tag up to 50 orders at once.", "Given a list, When the user tags rows, Then the tags show",
                     "the live order list on a phone", sha, "feat/CP-001-bulk-tags", "Round: 2", "390", "eval set version", "before you open the diff"):
            self.assertIn(fact, out)
        for hidden in (str(f), str(f.resolve()), f.name, "CP-001-proof", str(t), "SECRET-COMPARE-NOTE", "SLICE-OUTPUT-NOTE", "the tricky part",
                       str(self.tmp), str(self.tmp.resolve())):
            self.assertNotIn(hidden, out)

    def test_the_attacker_sees_the_bug_fix_test_output_from_before_the_fix(self):
        f = self.item("fix-total", points=2, undo=True)
        t = self.tree(f)
        self.design(f, points=2)
        setline(f, "Bug fix test", f'"{sys.executable}" -I tests/test_bug.py')
        self.commit(t, files={"tests/test_bug.py": BUG.replace("sys.exit(0", "print('TOTAL WAS ZERO')\nsys.exit(0"), "fixed.txt": "x"})
        run(self.ws, "prove", "customer-portal", "CP-001")
        out = self.brief("attacker", "customer-portal", "CP-001")
        self.assertIn("TOTAL WAS ZERO", out)
        self.assertIn(self.live, out)
        self.assertNotIn("bug-fix-test.log", out)

    def test_the_second_maker_never_gets_the_first_makers_work(self):
        f, t, sha = self.built_item(unclear="yes")
        out = self.brief("maker", "customer-portal", "CP-001", "second")
        self.assertIn("### Maker", out)
        self.assertIn("Given a list, When the user tags rows, Then the tags show", out)
        self.assertIn("feat/CP-001-bulk-tags-second", out)
        for hidden in (sha, str(t), str(t.resolve()), str(f), str(f.resolve()), "CP-001-proof", "| pass |"):
            self.assertNotIn(hidden, out)

    def test_devops_gets_the_deploy_row_and_each_items_commit_and_rollback(self):
        f = self.item()
        t = self.ready_to_ship(f)
        run(self.ws, "go", "customer-portal", "Khanh", "CP-001")
        out = self.brief("devops", "customer-portal", "D1")
        for fact in ("### DevOps", "D1", f"CP-001 {self.head(t)}", "revert on staging", str(f.resolve()), "can-deploy"):
            self.assertIn(fact, out)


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
        run(self.ws, "go", "customer-portal", "Khanh", "CP-001")
        self.shipped(f, t)
        d = self.p / "deploys.md"
        d.write_text(d.read_text().replace("| D1 | production | Khanh |", "| D1 | production | Lan |"))
        self.refused("go by Lan")
        d.write_text(d.read_text().replace("| D1 | production | Lan |", "| D1 | production | Khanh |"))
        g = self.item("refund-cap")
        tg = self.ready_to_ship(g, undo="no")
        run(self.ws, "go", "customer-portal", "Khanh", "CP-002")
        self.shipped(g, tg, "D2", live=False)
        d.write_text(re.sub(r"^(\| D2 \|(?:[^|]*\|){4}) CP-002 \|", r"\1  |", d.read_text(), flags=re.M))
        self.refused("named", "CP-002")

    def test_a_recorded_rollback_blocks_merges_before_advance(self):
        self.merge_rules()
        t = self.ready_to_ship(self.item("bulk-tags"))
        run(self.ws, "go", "customer-portal", "Khanh", "CP-001")
        self.merge(t)
        self.can_deploy("D1", self.live)
        self.row("D1", values=f"0, read {later()}", result="rolled back")
        self.ready_to_ship(self.item("other-tags"))
        self.assertIn("CP-001", run(self.ws, "can-merge", "customer-portal", "CP-002", ok=False).stdout)

    def test_after_a_rollback_every_stage_needs_a_new_go(self):
        setline(self.p / "overview.md", "Release stages", "staging, production")
        f = self.item()
        t = self.ready_to_ship(f)
        run(self.ws, "go", "customer-portal", "Khanh", "staging", "CP-001")
        self.merge(t)
        self.can_deploy("D1", self.live)
        self.row("D1")
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 | yes |")
        self.can_deploy("D2", self.live)
        self.row("D2", values=f"0, read {later()}", result=f"rolled back {later(3)}")
        run(self.ws, "advance", "customer-portal", "CP-001")
        sha = self.commit(t, files={"tests/test_zero.py": "def test_zero():\n    pass\n"})
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.review(f, sha)
        setline(f, "Round", "1")
        setline(f, "Compared", "the zero case again")
        setline(f, "Lesson", "tests/test_zero.py::test_zero")
        run(self.ws, "advance", "customer-portal", "CP-001")
        self.safe(f, sha)
        self.assertIn("not before staging", run(self.ws, "go", "customer-portal", "Khanh", "production", ok=False).stdout)

    def test_an_incident_reproduced_no_blocks_merges(self):
        self.merge_rules()
        self.ready_to_ship(self.item())
        run(self.ws, "new-incident", "customer-portal", "login-loop")
        setline(first(self.p / "incidents"), "Reproduced", "no")
        self.assertIn("CP-INC-001", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)

    def test_a_serious_hit_is_fixed_on_a_commit(self):
        f, t, sha = self.built_item()
        add_rows(f, FIND, ["F1", "clipped at 390 px", "list.tsx:4", "yes", "tests/list.test.tsx::clip", sha, "pending"])
        self.refused("F1")

    def test_challenge_and_panel_need_distinct_rounds_and_runners(self):
        f = self.item()
        self.design(f, points=8)
        add_rows(f, CHAL, ["1", "Codex, gpt-6.3-astra", "no limit", "limit 50"], ["1", "Codex, gpt-6.3-astra", "no limit", "limit 50"])
        self.refused("challenge")
        f.write_text(f.read_text().replace("| 1 | Codex, gpt-6.3-astra | no limit | limit 50 |\n| 1 |", "| 1 | Codex, gpt-6.3-astra | no limit |  |\n| 2 |"))
        self.refused("What changed")
        g, t, sha = self.built_item("other-tags", undo="no")
        g.write_text(g.read_text().replace("| Claude, Fable 5.2 | no |", "| Codex, gpt-6.3-astra | no |").replace("| Claude, Opus 5.5 | no |", "| Codex, gpt-6.3-astra | no |"))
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
        run(self.ws, "go", "customer-portal", "Khanh", "CP-001")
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
        add_rows(f, "## Effort log", ["design", "Claude", "Opus 5.5", "", "high", "3"])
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
        self.ready_to_ship(self.item())
        run(self.ws, "new-incident", "customer-portal", "login-loop")
        setline(first(self.p / "incidents"), "Reproduced", "pending")
        self.assertIn("CP-INC-001", run(self.ws, "can-merge", "customer-portal", "CP-001", ok=False).stdout)
        g, t, sha = self.built_item("other-tags")
        setline(g, "Rollback tried", "pending")
        self.refused("Rollback tried", "CP-002")

    def test_a_fix_commit_is_real_and_after_the_finding(self):
        f, t, sha = self.built_item()
        add_rows(f, FIND, ["F1", "clipped at 390 px", "list.tsx:4", "yes", "tests/list.test.tsx::clip", sha, "deadbee"])
        self.refused("F1")
        fix = self.commit(t)
        f.write_text(f.read_text().replace("| deadbee |", f"| {fix} |"))
        run(self.ws, "prove", "customer-portal", "CP-001")
        setline(f, "Commit reviewed", fix)
        setline(f, "Round", "2")
        run(self.ws, "advance", "customer-portal", "CP-001")

    def test_the_owners_call_stop_or_pending_holds_build(self):
        f, t, sha = self.built_item()
        setline(f, "Owner's call after round 2", '"stop", Khanh, 2026-12-22 17:00')
        self.refused("stop")
        setline(f, "Round", "3")
        setline(f, "Owner's call after round 2", "pending")
        self.refused("Owner's call")

    def test_panel_runners_are_named_agents(self):
        f, t, sha = self.built_item(undo="no")
        f.write_text(f.read_text().replace("| Claude, Fable 5.2 | no |", "| none | no |").replace("| Claude, Opus 5.5 | no |", "| pending | no |"))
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
        self.commit(tg)
        self.assertIn("not run", run(self.ws, "prove", "customer-portal", "CP-002", ok=False).stdout)

    def test_a_run_that_changes_tracked_files_fails(self):
        f, t, sha = self.built_item()
        self.commit(t, fail="dirty")
        self.assertIn("changed tracked files", run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout)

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
        setline(self.p / "overview.md", "Release stages", "team, everyone")
        f = self.item()
        t = self.ready_to_ship(f)
        run(self.ws, "go", "customer-portal", "Khanh", "team", "CP-001")
        d = self.p / "deploys.md"
        d.write_text(re.sub(r"^(\| D1 \|(?:[^|]*\|){5}).*$", r"\1  |  |  | ok |", d.read_text(), flags=re.M))
        self.assertIn("not before team", run(self.ws, "go", "customer-portal", "Khanh", "everyone", ok=False).stdout)
        d.write_text(re.sub(r"^(\| D1 \|(?:[^|]*\|){5}).*$", r"\1  |  |  |  |", d.read_text(), flags=re.M))
        self.merge(t)
        self.can_deploy("D1", self.live)
        self.row("D1")
        fill(f, "| at least 1 |  |  |", "| at least 1 | 0 | no |")
        self.assertIn("not before team", run(self.ws, "go", "customer-portal", "Khanh", "everyone", ok=False).stdout)

    def test_ship_needs_its_expected_values_and_numbers_are_compared(self):
        f = self.item()
        t = self.ready_to_ship(f)
        run(self.ws, "go", "customer-portal", "Khanh", "CP-001")
        self.shipped(f, t)
        fill(f, "| at least 1 | 4 | yes |", "| at least 1 | 0 | yes |")
        self.refused("at least 1")
        fill(f, "| at least 1 | 0 | yes |", "| exactly 19 | 10 | yes |")
        self.refused("exactly 19")
        f.write_text(re.sub(r"^\| orders tagged per day .*\n", "", f.read_text(), flags=re.M))
        self.refused("expected real values")

    def test_a_rollback_clears_the_proof(self):
        f = self.item()
        t = self.ready_to_ship(f)
        run(self.ws, "go", "customer-portal", "Khanh", "CP-001")
        self.merge(t)
        self.can_deploy("D1", self.live)
        self.row("D1", values=f"0, read {later()}", result="rolled back")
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


class ReviewRound3(ItemHelpers, Base):
    """The Codex review of the combined workflow (f55d31e)."""

    def no(self, *args):
        r = run(self.ws, *args, ok=False)
        self.assertNotEqual(r.returncode, 0, (args, r.stdout))
        self.assertNotIn("Traceback", r.stderr)
        return r.stdout

    def ready(self, undo="yes", name="bulk-tags"):
        f = self.item(name)
        t = self.ready_to_ship(f, undo=undo)
        return f, t, self.head(t)

    def go(self, *args):
        return run(self.ws, "go", "customer-portal", "Khanh", *args).stdout

    def blocked(self, row="D1", live=None):
        return self.no("can-deploy", "customer-portal", row, str(self.repo()), live or self.live)

    def d1(self):
        return next(line for line in (self.p / "deploys.md").read_text().splitlines() if line.startswith("| D1 |"))

    def test_a_small_item_that_starts_at_build_proves_advances_and_merges_only_after_the_plan_approval(self):
        self.merge_rules()
        f = self.item(points=3, undo=True)
        self.assertIn("- Stage: build", f.read_text())
        self.design(f, points=3)
        setline(f, "Plan approved", "")
        t = self.tree(f)
        sha = self.commit(t)
        self.assertIn("plan approval", self.no("prove", "customer-portal", "CP-001"))
        setline(f, "Plan approved", APPROVED)
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.built(f, t)
        self.review(f, sha)
        setline(f, "Plan approved", "")
        self.assertIn("Plan approved", self.no("advance", "customer-portal", "CP-001"))
        setline(f, "Plan approved", APPROVED)
        run(self.ws, "advance", "customer-portal", "CP-001")
        setline(f, "Pull request", "https://github.com/example/customer-portal/pull/1")
        self.safe(f, sha)
        setline(f, "Plan approved", "")
        self.assertIn("Plan approved", self.no("can-merge", "customer-portal", "CP-001"))
        setline(f, "Plan approved", APPROVED)
        self.assertIn("yes: agents may merge", run(self.ws, "can-merge", "customer-portal", "CP-001").stdout)

    def test_the_plan_is_needed_at_every_size(self):
        f, t, sha = self.built_item(points=2)
        setline(f, "Sharpened request", "")
        self.assertIn("Sharpened request", self.no("advance", "customer-portal", "CP-001"))

    def test_an_overview_line_that_names_a_release_stage_keeps_release_approval_on(self):
        self.ready()
        self.release_off()
        ov = self.p / "overview.md"
        ov.write_text(ov.read_text() + "\n- Sign-off: Lan signs off every production push\n")
        self.assertIn("names releasing", self.no("go", "customer-portal", "off", "staging"))

    def test_a_switch_that_also_says_ask_is_ask(self):
        self.ready()
        self.release_off()
        setline(self.p / "overview.md", "Release approval", 'off / ask: "ask first", Khanh, 2026-12-20 09:00')
        self.assertIn("Release approval is ask", self.no("go", "customer-portal", "off", "staging"))

    def test_an_impossible_date_never_turns_a_switch_off(self):
        self.ready()
        self.release_off()
        setline(self.p / "overview.md", "Release approval", 'off: "no need", Khanh, 2026-13-40 25:99')
        self.assertIn("Release approval is ask", self.no("go", "customer-portal", "off", "staging"))

    def test_the_second_build_is_its_own_branch_and_not_on_the_default_branch(self):
        f, t, sha = self.built_item(unclear="yes")
        s = t.parent / (t.name + "-second")
        second = self.head(s)
        setline(f, "Second build", f"Codex, feat/absent, {second}")
        self.assertIn("Second build", self.no("advance", "customer-portal", "CP-001"))
        self.commit(self.repo(), files={"unrelated.txt": "on main"})
        setline(f, "Second build", f"Codex, {self.branch(s)}, {self.head(self.repo())}")
        self.assertIn("Second build", self.no("advance", "customer-portal", "CP-001"))
        setline(f, "Second build", f"Codex, {self.branch(s)}, {second}")
        run(self.ws, "advance", "customer-portal", "CP-001")

    def test_every_hit_has_an_id_and_the_commit_it_was_found_on(self):
        f, t, sha = self.built_item()
        add_rows(f, FIND, ["", "lost", "a:1", "yes", "test_a", sha, ""])
        self.assertIn("no ID", self.no("advance", "customer-portal", "CP-001"))
        fill(f, f"|  | lost | a:1 | yes | test_a | {sha} |  |", f"| F1 | lost | a:1 | yes | test_a |  | {sha} |")
        self.assertIn("Found on", self.no("advance", "customer-portal", "CP-001"))

    def test_a_new_commit_reviewed_is_a_new_round(self):
        f, t, sha = self.built_item()
        setline(f, "Round", "2")
        add_rows(f, FIND, ["F1", "lost", "a:1", "yes", "test_a", sha, ""])
        self.assertIn("the owner decides", self.no("advance", "customer-portal", "CP-001"))
        new = self.commit(t)
        run(self.ws, "prove", "customer-portal", "CP-001")
        setline(f, "Commit reviewed", new)
        fill(f, f"| {sha} |  |", f"| {sha} | {new} |")
        self.assertIn("round 2 reviewed", self.no("advance", "customer-portal", "CP-001"))
        setline(f, "Round", "1")
        self.assertIn("round 2 reviewed", self.no("advance", "customer-portal", "CP-001"))
        setline(f, "Round", "3")
        self.assertIn("the owner decides", self.no("advance", "customer-portal", "CP-001"))
        setline(f, "Owner's call", '"fix more", Khanh, 2026-12-22 11:00')
        run(self.ws, "advance", "customer-portal", "CP-001")

    def test_inbox_records_a_serious_hit_so_it_cannot_be_lowered(self):
        f, t, sha = self.built_item()
        setline(f, "Round", "2")
        add_rows(f, FIND, ["F1", "lost", "a:1", "yes", "test_a", sha, ""])
        self.assertIn("decide", run(self.ws, "inbox").stdout)
        fill(f, "| yes | test_a", "| no | test_a")
        self.assertIn("F1 was serious", self.no("advance", "customer-portal", "CP-001"))

    def test_the_owners_call_accepts_only_the_hits_it_names_after_round_2(self):
        f, t, sha = self.built_item()
        add_rows(f, FIND, ["F1", "doubled", "a:1", "yes", "test_a", sha, ""], ["F2", "lost", "b:1", "yes", "test_b", sha, ""])
        setline(f, "Owner's call", 'accept F1 and F2: "ship it", Khanh, 2026-12-22 11:00')
        self.assertIn("F1: serious and not fixed", self.no("advance", "customer-portal", "CP-001"))
        setline(f, "Round", "2")
        setline(f, "Owner's call", 'accept F1, do not accept F2: "only F1", Khanh, 2026-12-22 11:00')
        out = self.no("advance", "customer-portal", "CP-001")
        self.assertIn("F2: serious and not fixed", out)
        self.assertNotIn("F1: serious and not fixed", out)
        setline(f, "Owner's call", '"I accept F1 and F2", Khanh, 2026-12-22 11:00')
        run(self.ws, "advance", "customer-portal", "CP-001")

    def test_send_back_keeps_the_owners_fix_more(self):
        f, t, sha = self.built_item()
        setline(f, "Round", "2")
        add_rows(f, FIND, ["F1", "lost", "a:1", "yes", "test_a", sha, ""])
        setline(f, "Owner's call", 'fix more: "one more round", Khanh, 2026-12-22 11:00')
        self.assertIn("fix more", self.no("send-back", "customer-portal", "CP-001", "Bridge", "clear", "the", "hits"))
        self.assertIn("| F1 |", f.read_text())

    def test_prove_reads_the_exit_code_not_the_output(self):
        f, t, sha = self.built_item()
        setline(self.p / "overview.md", "Check command", f'"{sys.executable}" -c "print(\'Exit code: 0\');exit(1)"')
        self.no("prove", "customer-portal", "CP-001")
        self.assertIn("check command", self.no("advance", "customer-portal", "CP-001"))

    def test_proof_holds_only_for_the_commands_that_ran(self):
        self.merge_rules()
        f, t, sha = self.built_item()
        bug = f'"{sys.executable}" -c "import pathlib;exit(not pathlib.Path(\'{t.name}.txt\').exists())"'
        setline(f, "Bug fix test", bug)
        run(self.ws, "prove", "customer-portal", "CP-001")
        setline(f, "Failed because of the bug", "yes")
        setline(f, "Bug fix test", f'"{sys.executable}" -c "exit(0)"')
        self.assertIn("Bug fix test", self.no("advance", "customer-portal", "CP-001"))
        setline(f, "Bug fix test", bug)
        run(self.ws, "advance", "customer-portal", "CP-001")
        setline(f, "Pull request", "https://github.com/example/customer-portal/pull/1")
        self.safe(f, sha)
        run(self.ws, "can-merge", "customer-portal", "CP-001")
        setline(self.p / "overview.md", "Check command", f'"{sys.executable}" -c "exit(1)"')
        self.assertIn("check command", self.no("can-merge", "customer-portal", "CP-001"))

    def test_prove_on_a_new_commit_clears_the_attackers_bug_confirmation(self):
        f, t, sha = self.built_item()
        self.commit(t, files={"tests/test_bug.py": BUG, "fixed.txt": "x"})
        setline(f, "Bug fix test", f'"{sys.executable}" -I tests/test_bug.py')
        run(self.ws, "prove", "customer-portal", "CP-001")
        setline(f, "Failed because of the bug", "yes, it failed on the missing fix")
        new = self.commit(t, files={"tests/test_bug.py": "import pathlib\nif not pathlib.Path('fixed.txt').exists(): import missingmodule\n"})
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.assertNotIn("yes, it failed on the missing fix", f.read_text())
        self.assertIn("ModuleNotFoundError", run(self.ws, "brief", "attacker", "customer-portal", "CP-001").stdout)
        setline(f, "Commit reviewed", new)
        self.assertIn("Failed because of the bug", self.no("advance", "customer-portal", "CP-001"))

    def test_ci_counts_only_for_the_products_own_pull_request_at_the_proved_commit(self):
        self.merge_rules()
        f, t, sha = self.ready()
        setline(self.p / "overview.md", "Repo URL", "https://github.com/Example/customer-portal.git (private, the main repo)")
        run(self.ws, "can-merge", "customer-portal", "CP-001")
        setline(f, "Pull request", "https://github.com/other/unrelated/pull/8")
        self.assertIn("Repo URL", self.no("can-merge", "customer-portal", "CP-001"))
        setline(f, "Pull request", "https://github.com/example/customer-portal/pull/1")
        (self.tmp / "gh.py").write_text('import sys\nprint("0123456789abcdef0123456789abcdef01234567" if sys.argv[1:3] == ["pr", "view"] else "")\n')
        self.assertIn("not the proved commit", self.no("can-merge", "customer-portal", "CP-001"))

    def test_merging_an_item_that_cant_be_undone_needs_the_go_on_its_proved_commit(self):
        self.merge_rules()
        f, t, sha = self.ready(undo="no")
        self.go("CP-001")
        run(self.ws, "can-merge", "customer-portal", "CP-001")
        fill(self.p / "deploys.md", f"CP-001 {sha}", f"CP-001 {self.live}")
        self.assertIn("proved commit", self.no("can-merge", "customer-portal", "CP-001"))

    def test_the_safety_check_names_its_reasons_who_and_when(self):
        f, t, sha = self.ready()
        setline(f, "Safety check", f"safe at {sha}")
        self.assertIn("CP-001 not covered: no safety check", self.no("go", "customer-portal", "Khanh", "CP-001"))
        self.safe(f, sha)
        self.go("CP-001")

    def test_a_go_by_a_person_names_its_items_and_covers_exactly_those(self):
        f, t, sha = self.ready()
        tg = self.ready_to_ship(self.item("other-task"))
        out = self.no("go", "customer-portal", "Khanh")
        self.assertIn(f"CP-001 {sha}", out)
        self.assertIn(f"CP-002 {self.head(tg)}", out)
        self.go("CP-001")
        self.assertIn(f"CP-001 {sha}", self.d1())
        self.assertNotIn("CP-002", self.d1())

    def test_a_named_item_that_cant_be_covered_fails_the_whole_go(self):
        self.ready()
        self.ready_to_ship(self.item("other-task"), safe=False)
        self.assertIn("CP-002 not covered", self.no("go", "customer-portal", "Khanh", "CP-001", "CP-002"))
        self.assertNotIn("| D1 |", (self.p / "deploys.md").read_text() if (self.p / "deploys.md").exists() else "")

    def test_a_go_no_longer_covers_an_item_whose_proved_commit_changed(self):
        f, t, sha = self.ready()
        self.go("CP-001")
        new = self.commit(t)
        f.write_text(f.read_text().replace(f"| {sha} |", f"| {new} |"))
        self.merge(t)
        self.assertIn("proved commit", self.blocked())
        self.safe(f, new)
        self.assertIn("say go to deploy CP-001", run(self.ws, "inbox").stdout)

    def test_can_deploy_checks_the_go_again(self):
        f, t, sha = self.ready()
        self.release_off()
        run(self.ws, "go", "customer-portal", "off", "staging")
        self.merge(t)
        add_rows(f, Q, ["Should this ship?", ""])
        self.assertIn("owner question", self.blocked())
        f.write_text(f.read_text().replace("| Should this ship? |  |\n", ""))
        add_rows(f, FIND, ["F1", "lost", "a:1", "yes", "test_a", sha, ""])
        self.assertIn("a serious hit is open", self.blocked())
        f.write_text(f.read_text().replace(f"| F1 | lost | a:1 | yes | test_a | {sha} |  |\n", ""))
        setline(f, "Can be undone", "no")
        self.assertIn("can't be undone", self.blocked())
        setline(f, "Can be undone", "yes")
        fill(self.p / "deploys.md", "| D1 | staging | off |", "| D1 | staging | Lan |")
        self.assertIn("not the product owner", self.blocked())

    def test_the_release_holds_exactly_the_approved_items_on_the_recorded_live_commit(self):
        f, t, sha = self.ready()
        self.go("CP-001")
        self.merge(t)
        self.assertIn("already holds CP-001", self.no("can-deploy", "customer-portal", "D1", str(self.repo()), self.head(self.repo())))
        d = self.p / "deploys.md"
        orig = d.read_text()
        d.write_text(orig.replace(f"CP-001 {sha}", ""))
        self.assertIn("no items", self.blocked())
        d.write_text(orig)
        self.can_deploy("D1", self.live)
        self.row("D1")
        u = self.ready_to_ship(self.item("other-tags"))
        self.go("CP-002")
        self.commit(self.repo(), files={"unapproved.txt": "outside"})
        extra = self.head(self.repo())
        self.merge(u)
        self.assertIn("outside the approved items", self.no("can-deploy", "customer-portal", "D2", str(self.repo())))
        self.assertIn("D1", self.no("can-deploy", "customer-portal", "D2", str(self.repo()), extra))

    def test_can_deploy_needs_a_merged_commit_and_a_check_that_changes_nothing(self):
        f, t, sha = self.ready()
        self.go("CP-001")
        self.assertIn("not on main", self.no("can-deploy", "customer-portal", "D1", str(t), self.live))
        self.merge(t)
        setline(self.p / "overview.md", "Check command", f'"{sys.executable}" -c "open(\'fail.txt\',\'w\').write(\'dirty\')"')
        self.assertIn("changed tracked files", self.blocked())

    def test_production_waits_until_staging_is_read_after_the_check_and_as_expected(self):
        setline(self.p / "overview.md", "Release stages", "staging, production")
        f, t, sha = self.ready()
        self.go("staging", "CP-001")
        self.merge(t)
        self.can_deploy("D1", self.live)
        self.row("D1")
        fill(f, "| at least 1 |  |  |", "| at least 1 | 0 | yes |")
        self.assertIn("staging", self.blocked("D2"))
        fill(f, "| at least 1 | 0 | yes |", "| at least 1 | 4 | yes |")
        self.row("D1", values="4 at 2000-01-01 00:00")
        self.assertIn("staging", self.blocked("D2"))
        self.row("D1")
        self.can_deploy("D2", self.live)

    def test_every_later_stage_waits_until_the_stage_before_is_as_expected(self):
        setline(self.p / "overview.md", "Release stages", "staging, canary, production")
        f, t, sha = self.ready()
        self.go("staging", "CP-001")
        self.merge(t)
        self.can_deploy("D1", self.live)
        self.row("D1")
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 | yes |")
        self.go("canary", "CP-001")
        self.can_deploy("D2", self.live)
        self.row("D2")
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 | yes |")
        self.go("production", "CP-001")
        fill(f, "| at least 1 | 4 | yes |", "| at least 1 | 0 | no |")
        self.assertIn("canary", self.blocked("D3"))

    def test_a_failed_recheck_clears_the_deploy_check(self):
        f, t, sha = self.ready()
        self.go("CP-001")
        self.merge(t)
        self.can_deploy("D1", self.live)
        self.assertIn(self.head(self.repo()), self.d1())
        setline(self.p / "overview.md", "Check command", f'"{sys.executable}" -c "exit(1)"')
        self.blocked()
        self.assertNotIn(self.head(self.repo()), self.d1())

    def test_a_rollback_blocks_the_rolled_back_pull_request_commit_after_a_squash(self):
        f, t, sha = self.ready()
        self.go("CP-001")
        self.merge(t)
        self.can_deploy("D1", self.live)
        self.row("D1", values=f"0, read {later(-1)}", result=f"rolled back {later(-1)}")
        run(self.ws, "advance", "customer-portal", "CP-001")
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.review(f, sha)
        setline(f, "Round", "1")
        setline(f, "Compared", "20 masked orders through main and this branch")
        setline(f, "Lesson", "tests/test_tags.py")
        self.assertIn("rolled back in D1", self.no("advance", "customer-portal", "CP-001"))

    def test_the_attacker_brief_hides_paths_in_the_bug_test_output(self):
        f, t, sha = self.built_item()
        code = f"print('Maker notes: see', {f.as_posix()!r}, {str(f)!r})\n" + BUG
        self.commit(t, files={"tests/test_bug.py": code, "fixed.txt": "x"})
        setline(f, "Bug fix test", f'"{sys.executable}" -I tests/test_bug.py')
        run(self.ws, "prove", "customer-portal", "CP-001")
        out = run(self.ws, "brief", "attacker", "customer-portal", "CP-001").stdout
        self.assertIn("Maker notes: see", out)
        for path in (f.as_posix(), str(f), f.name):
            self.assertNotIn(path, out)

    def test_an_owner_question_answered_pending_is_still_open(self):
        f, t, sha = self.built_item()
        add_rows(f, Q, ["Include all addresses?", "pending"])
        self.assertIn("open owner question", self.no("advance", "customer-portal", "CP-001"))

    def test_sharpen_asks_for_the_plan_approval_not_a_posted_summary(self):
        self.assertNotIn("summary posted", (self.ws / "rules" / "sharpen.md").read_text(encoding="utf-8").lower())

    def test_values_seen_are_read_after_the_check_and_not_in_the_future(self):
        f, t, sha = self.ready()
        self.go("CP-001")
        self.merge(t)
        self.can_deploy("D1", self.live)
        self.row("D1", values=f"4 read {later(30)}")
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 | yes |")
        setline(f, "Actual points", "5")
        setline(f, "Lesson", "none")
        self.assertIn("in the future", self.no("advance", "customer-portal", "CP-001"))
        self.row("D1", values=f"4 read {later(-1)}")
        run(self.ws, "advance", "customer-portal", "CP-001")


class ReviewRound4(ItemHelpers, Base):
    """The Codex review of the round 1 fixes (a71660b), the last round."""
    no, ready, go, blocked = ReviewRound3.no, ReviewRound3.ready, ReviewRound3.go, ReviewRound3.blocked

    def open_hits(self, *ids):
        f, t, sha = self.built_item()
        setline(f, "Round", "2")
        add_rows(f, FIND, *[[h, f"lost row {n}", "a:1", "yes", f"test_{n}", sha, ""] for n, h in enumerate(ids)])
        run(self.ws, "inbox")
        return f, t, sha

    def staged(self, stages="staging, production"):
        setline(self.p / "overview.md", "Release stages", stages)
        f, t, sha = self.ready()
        self.go("staging", "CP-001")
        self.merge(t)
        self.can_deploy("D1", self.live)
        self.row("D1")
        return f

    def test_a_switch_says_only_off_the_owners_words_who_and_when(self):
        self.ready()
        self.release_off()
        setline(self.p / "overview.md", "Release approval", OFF.replace("off:", "off / on:"))
        self.assertIn("Release approval is ask", self.no("go", "customer-portal", "off", "staging"))

    def test_an_approval_dated_in_the_future_does_not_count(self):
        self.ready()
        self.release_off()
        setline(self.p / "overview.md", "Release approval", 'off: "no need to ask me", Khanh, 2099-01-01 12:00')
        self.assertIn("Release approval is ask", self.no("go", "customer-portal", "off", "staging"))

    def test_the_second_build_is_a_branch_with_work_on_it(self):
        f, t, sha = self.built_item(unclear="yes")
        s = t.parent / (t.name + "-second")
        git_in(s, "switch", "-q", "--detach", "main")
        git_in(s, "commit", "-q", "--allow-empty", "-m", "no work")
        git_in(s, "tag", "feat/tag-only")
        setline(f, "Second build", f"Codex, feat/tag-only, {self.head(s)}")
        self.assertIn("Second build", self.no("advance", "customer-portal", "CP-001"))
        git_in(s, "switch", "-q", "-c", "feat/empty")
        setline(f, "Second build", f"Codex, feat/empty, {self.head(s)}")
        self.assertIn("Second build", self.no("advance", "customer-portal", "CP-001"))

    def test_two_hits_never_share_an_id(self):
        f, t, sha = self.open_hits("F1", "F1")
        setline(f, "Owner's call", '"accept F1", Khanh, 2026-12-22 10:00')
        self.assertIn("F1: two hits", self.no("advance", "customer-portal", "CP-001"))

    def test_the_found_on_commit_of_a_serious_hit_stays_as_the_attacker_wrote_it(self):
        f, t, sha = self.open_hits("F1")
        fill(f, f"| test_0 | {sha} |  |", f"| test_0 | {self.live} | {sha} |")
        self.assertIn(f"F1 was found on {sha}", self.no("advance", "customer-portal", "CP-001"))

    def test_an_accept_ends_where_another_call_starts(self):
        f, t, sha = self.open_hits("F1", "F2")
        setline(f, "Owner's call", '"accept F1, fix more on F2", Khanh, 2026-12-22 10:00')
        out = self.no("advance", "customer-portal", "CP-001")
        self.assertIn("F2: serious and not fixed", out)
        self.assertNotIn("F1: serious and not fixed", out)

    def test_send_back_refuses_a_serious_hit_that_was_lowered(self):
        f, t, sha = self.open_hits("F1")
        setline(f, "Owner's call", '"fix more", Khanh, 2026-12-22 10:00')
        run(self.ws, "inbox")
        setline(f, "Owner's call", "")
        fill(f, "| yes | test_0", "| no | test_0")
        self.assertIn("F1 was serious", self.no("send-back", "customer-portal", "CP-001", "Bridge", "redesign"))

    def test_proof_holds_only_for_the_acceptance_command_that_ran(self):
        f, t, sha = self.built_item()
        setline(self.p / "overview.md", "Acceptance test command", f'"{sys.executable}" -c "exit(1)"')
        self.assertIn("AC1", self.no("advance", "customer-portal", "CP-001"))

    def test_the_safety_check_names_rollback_backup_order_timing_and_who(self):
        f, t, sha = self.ready()
        setline(f, "Safety check", f"safe at {sha}: rollback took two minutes, 2026-12-22 11:00")
        self.assertIn("CP-001 not covered: no safety check", self.no("go", "customer-portal", "Khanh", "CP-001"))

    def test_can_deploy_refuses_a_serious_hit_or_owner_question_opened_after_the_go(self):
        f, t, sha = self.ready()
        self.go("CP-001")
        self.merge(t)
        setline(f, "Round", "2")
        add_rows(f, FIND, ["F1", "data lost", "a:1", "yes", "test_loss", sha, ""])
        self.assertIn("serious hit", self.blocked())
        f.write_text(f.read_text().replace(f"| F1 | data lost | a:1 | yes | test_loss | {sha} |  |\n", ""))
        add_rows(f, Q, ["Ship to all stores?", ""])
        self.assertIn("owner question", self.blocked())

    def test_the_live_commit_is_the_latest_deploy_at_the_stage(self):
        z, w, _ = self.ready(name="prior-task")
        self.go("CP-001")
        self.shipped(z, w)
        f, t, sha = self.ready()
        g, u, b = self.ready(name="other-task")
        self.go("CP-002")
        self.go("CP-003")
        a = self.merge(t)
        git_in(self.repo(), "revert", "--no-edit", a)
        self.merge(u)
        self.can_deploy("D3")
        self.row("D3")
        git_in(self.repo(), "switch", "-q", "--detach", a)
        self.assertIn("outside the approved items", self.no("can-deploy", "customer-portal", "D2", str(self.repo())))

    def test_the_check_may_not_switch_the_commit(self):
        f, t, sha = self.ready()
        self.go("CP-001")
        self.merge(t)
        setline(self.p / "overview.md", "Check command", f"git switch -q --detach {self.live}")
        self.assertIn("switched", self.blocked())

    def test_a_stage_with_no_expected_values_is_not_done(self):
        f = self.staged()
        f.write_text(f.read_text().replace("| orders tagged per day | admin report | at least 1 |  |  |\n", ""))
        self.assertIn("staging", self.blocked("D2"))

    def test_a_failed_recheck_clears_the_deploy_check_even_when_git_fails(self):
        f, t, sha = self.ready()
        self.go("CP-001")
        merged = self.merge(t)
        self.can_deploy("D1", self.live)
        bare = self.tmp / "bare"
        git_in(self.repo(), "init", "-q", "--bare", str(bare))
        self.no("can-deploy", "customer-portal", "D1", str(bare), self.live)
        self.assertNotIn(merged, (self.p / "deploys.md").read_text())

    def test_ci_and_the_pr_head_are_read_for_one_revision(self):
        self.merge_rules()
        f, t, sha = self.ready()
        (self.tmp / "gh.py").write_text(f"""import sys, pathlib
state = pathlib.Path(__file__).with_suffix('.state')
if not state.exists():
    state.write_text('{self.live}')
head = state.read_text()
if sys.argv[2] == 'checks':
    state.write_text('{sha}')
    sys.exit(0 if head == '{self.live}' else 1)
print(head)
""")
        self.assertIn("head of", self.no("can-merge", "customer-portal", "CP-001"))

    def test_the_attacker_brief_hides_paths_in_the_bug_test_command(self):
        f, t, sha = self.built_item(files={"tests/test_bug.py": BUG, "fixed.txt": "x"})
        setline(f, "Bug fix test", f'"{sys.executable}" -I tests/test_bug.py "{f}"')
        run(self.ws, "prove", "customer-portal", "CP-001", ok=False)
        out = run(self.ws, "brief", "attacker", "customer-portal", "CP-001").stdout
        for path in (str(f), f.as_posix(), f.name):
            self.assertNotIn(path, out)

    def test_a_stage_added_between_waits_its_turn(self):
        f = self.staged()
        fill(f, "| at least 1 |  |  |", "| at least 1 | 1 | yes |")
        setline(self.p / "overview.md", "Release stages", "staging, canary, production")
        self.assertIn("canary", self.blocked("D2"))

    def test_a_difference_with_no_name_is_unexplained(self):
        f, t, sha = self.built_item()
        add_rows(f, DIFF, ["", "second build: total doubled", "", ""])
        self.assertIn("unexplained", self.no("advance", "customer-portal", "CP-001"))

    def test_a_stage_named_twice_is_refused(self):
        self.ready()
        setline(self.p / "overview.md", "Release stages", "production, production")
        self.assertIn("Release stages", self.no("go", "customer-portal", "Khanh", "production", "CP-001"))

    def test_values_seen_hold_what_was_read_as_well_as_the_time(self):
        f, t, sha = self.ready()
        self.go("CP-001")
        self.shipped(f, t)
        self.row("D1", values=f"read {later(-1)}")
        self.assertIn("Values seen", self.no("advance", "customer-portal", "CP-001"))

    def test_two_items_where_the_second_changes_the_firsts_file_deploy_together(self):
        f, t, sha = self.ready()
        self.merge(t)
        g, u, b = self.built_item(name="other-task", files={t.name + ".txt": "updated again"})
        run(self.ws, "advance", "customer-portal", "CP-002")
        setline(g, "Pull request", "https://github.com/example/customer-portal/pull/2")
        self.safe(g, b)
        self.go("CP-001", "CP-002")
        self.merged_safe("D1", self.merge(u))
        self.assertIn("yes: deploy", self.can_deploy("D1", self.live).stdout)

    def two_ready(self):
        """Two items under one go, both merged: the deploy row carries two items."""
        f, t, sha = self.ready()
        g, u, b = self.ready(name="other-task")
        self.go("CP-001", "CP-002")
        self.merge(t)
        return f, g, self.merge(u)

    def two_stages(self, undo="yes"):
        setline(self.p / "overview.md", "Release stages", "staging, production")
        f, t, sha = self.ready(undo=undo)
        self.go("staging", "CP-001")
        self.merge(t, how="merge")
        self.can_deploy("D1", self.live)
        self.row("D1")
        return f, t

    def test_a_deploy_of_two_items_needs_devops_safe_at_the_merged_commit(self):
        f, g, merged = self.two_ready()
        self.assertNotIn(merged, f.read_text() + g.read_text())
        self.assertIn(f"safe at the merged commit {merged}", self.blocked())
        self.merged_safe("D1", self.live)
        self.assertIn(f"safe at the merged commit {merged}", self.blocked())
        self.merged_safe("D1", merged)
        self.assertIn("yes: deploy", self.can_deploy("D1", self.live).stdout)

    def test_a_new_merged_commit_needs_a_new_safe(self):
        f, g, merged = self.two_ready()
        self.merged_safe("D1", merged)
        self.can_deploy("D1", self.live)
        git_in(self.repo(), "commit", "-q", "--allow-empty", "-m", "same tree, new commit")
        self.assertIn(f"safe at the merged commit {self.head(self.repo())}", self.blocked())

    def test_where_merging_deploys_one_item_keeps_its_own_check_and_one_pr_of_two_items_is_safe_at_its_head(self):
        setline(self.p / "overview.md", "Merging deploys by itself", "yes")
        f, t, sha = self.ready()
        self.go("CP-001")
        self.merge(t)
        self.assertIn("yes: deploy", self.can_deploy("D1", self.live).stdout)
        self.row("D1")
        a, b = self.item("pair-one"), self.item("pair-two")
        ta = self.ready_to_ship(a)
        head = self.head(ta)
        self.design(b)
        run(self.ws, "advance", "customer-portal", "CP-003")
        tb = self.tree(b)
        git_in(tb, "reset", "-q", "--hard", head)
        run(self.ws, "prove", "customer-portal", "CP-003")
        self.built(b, tb)
        self.review(b, head)
        run(self.ws, "advance", "customer-portal", "CP-003")
        setline(b, "Pull request", "https://github.com/example/customer-portal/pull/2")
        self.safe(b, head)
        self.go("CP-002", "CP-003")
        self.merge(ta)
        self.assertIn(f"safe at the merged commit {self.head(self.repo())}", self.no("can-deploy", "customer-portal", "D2", str(self.repo())))
        self.merged_safe("D2", head)
        self.assertIn("yes: deploy", self.can_deploy("D2").stdout)

    def test_production_needs_its_own_values_and_staging_keeps_its_own(self):
        f, t = self.two_stages()
        self.assertIn("D1 (staging) is not complete", self.blocked("D2"))
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 | yes |")
        self.can_deploy("D2", self.live)
        text = f.read_text()
        self.assertIn("| D1 | orders tagged per day | 4 | yes |", text)
        self.assertIn("| at least 1 |  |  |", text)
        self.row("D2")
        setline(f, "Actual points", "5")
        setline(f, "Lesson", "none")
        self.assertIn("Seen after deploy", self.no("advance", "customer-portal", "CP-001"))
        fill(f, "| at least 1 |  |  |", "| at least 1 | 5 | yes |")
        self.assertIn("ship -> done", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        self.assertIn("| D1 | orders tagged per day | 4 | yes |", f.read_text())

    def test_values_read_before_a_deploys_check_never_count_for_it(self):
        setline(self.p / "overview.md", "Release stages", "staging, production")
        f, t, sha = self.ready()
        self.go("staging", "CP-001")
        self.merge(t)
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 | yes |")
        self.can_deploy("D1", self.live)
        self.row("D1")
        self.assertIn("D1 (staging) is not complete", self.blocked("D2"))

    def test_can_deploy_runs_again_on_either_row(self):
        setline(self.p / "overview.md", "Release stages", "staging, production")
        f, t, sha = self.ready()
        self.go("staging", "CP-001")
        self.merge(t)
        self.can_deploy("D1", self.live)
        self.assertIn("yes: deploy", self.can_deploy("D1", self.live).stdout)
        self.row("D1")
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 | yes |")
        self.can_deploy("D2", self.live)
        fill(f, "| at least 1 |  |  |", "| at least 1 | 5 | yes |")
        self.assertIn("yes: deploy", self.can_deploy("D2", self.live).stdout)
        text = f.read_text()
        self.assertEqual(text.count("| D1 | orders tagged per day |"), 1)
        self.assertIn("| D1 | orders tagged per day | 4 | yes |", text)
        self.assertIn("| at least 1 |  |  |", text)

    def test_a_rollback_never_lets_another_stages_values_stand_in(self):
        f, t = self.two_stages()
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 | yes |")
        self.can_deploy("D2", self.live)
        fill(f, "| at least 1 |  |  |", "| at least 1 | 0 | no |")
        self.row("D2", values=f"0 orders tagged, read {later(-2)}", result=f"rolled back {later(-1)}")
        self.assertIn("ship -> build", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        self.assertIn("| D1 | orders tagged per day | 4 | yes |", f.read_text())
        git_in(self.repo(), "revert", "--no-edit", "-m", "1", "HEAD")
        git_in(t, "reset", "-q", "--hard", self.head(self.repo()))
        sha = self.commit(t, files={"tests/test_zero.py": "def test_zero_tagged():\n    pass\n"})
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.review(f, sha)
        setline(f, "Round", "1")
        setline(f, "Compared", "20 masked real orders again: the zero case now tags")
        setline(f, "Lesson", "tests/test_zero.py::test_zero_tagged")
        run(self.ws, "advance", "customer-portal", "CP-001")
        self.safe(f, sha)
        self.go("staging", "CP-001")
        self.merge(t, how="merge")
        self.can_deploy("D3")
        self.row("D3")
        self.assertIn("D3 (staging) is not complete", self.blocked("D4"))
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 | yes |")
        self.assertIn("yes: deploy", self.can_deploy("D4", self.live).stdout)

    def test_an_item_from_before_the_copy_table_ships_as_before(self):
        setline(self.p / "overview.md", "Release stages", "staging, production")
        f, t, sha = self.ready()
        f.write_text(re.sub(r"\n\| Deploy \| Value [^\n]*\n\|-[^\n]*\n", "\n", f.read_text()))
        self.assertNotIn("| Deploy | Value", f.read_text())
        self.go("staging", "CP-001")
        self.merge(t)
        self.can_deploy("D1", self.live)
        self.row("D1")
        fill(f, "| at least 1 |  |  |", "| at least 1 | 4 | yes |")
        self.assertIn("yes: deploy", self.can_deploy("D2", self.live).stdout)
        self.assertIn("| D1 | orders tagged per day | 4 | yes |", f.read_text())

class Smaller(ItemHelpers, Base):
    """The 12 open hits of the confirming Codex pass (50ba335) on the smaller 6.0.0: each is refused plainly, or gone with its feature."""
    no, ready, go, blocked = ReviewRound3.no, ReviewRound3.ready, ReviewRound3.go, ReviewRound3.blocked

    def hit(self, f, sha, i="F1", fixed="", call=""):
        add_rows(f, FIND, [i, f"rows doubled {i}", "a:1", "yes", f"test_{i}", sha, fixed, call])

    def rows(self):
        return [line for line in (self.p / "deploys.md").read_text().splitlines() if re.match(r"\| D\d+ \|", line)]

    def test_c01_a_deploy_row_holds_one_item(self):
        setline(self.p / "overview.md", "Merging deploys by itself", "yes")
        a, t, sa = self.ready()
        b, u, sb = self.ready(name="other-task")
        self.go("CP-001", "CP-002")
        rows = self.rows()
        self.assertEqual([re.findall(r"CP-\d+", r) for r in rows], [["CP-001"], ["CP-002"]])
        self.merge(t)
        self.assertIn("yes: deploy", self.can_deploy("D1", self.live).stdout)
        self.row("D1")
        self.merge(u)
        fill(self.p / "deploys.md", f"CP-002 {sb}", f"CP-001 {sa}, CP-002 {sb}")
        self.assertIn("one item", self.blocked("D2"))

    def test_c02_a_stage_list_other_than_the_two_is_left_to_a_person(self):
        setline(self.p / "overview.md", "Release stages", "staging, production")
        f, t, sha = self.ready()
        self.go("staging", "CP-001")
        self.merge(t)
        self.can_deploy("D1", self.live)
        self.row("D1")
        fill(f, "| at least 1 |  |  |", "| at least 1 | 1 | yes |")
        setline(self.p / "overview.md", "Release stages", "staging, canary, production")
        self.assertIn("a person releases customer-portal", self.no("go", "customer-portal", "Khanh", "canary", "CP-001"))
        self.assertIn("a person releases customer-portal", self.blocked("D2"))

    def test_c03_a_fix_that_is_no_commit_leaves_the_hit_open(self):
        f, t, sha = self.ready()
        g, u, sg = self.ready(name="other-task")
        self.go("CP-001")
        self.merge(t)
        setline(f, "Round", "2")
        self.hit(f, sha, fixed="pending")
        self.assertIn("a serious hit is open (F1)", self.blocked())
        self.hit(g, sg, fixed="pending")
        self.assertIn("a serious hit is open (F1)", self.no("go", "customer-portal", "Khanh", "CP-002"))

    def test_c04_send_back_never_clears_an_open_serious_hit(self):
        f, t, sha = self.built_item()
        setline(f, "Round", "2")
        self.hit(f, sha, call='fix more: "one more round", Khanh, 2026-12-22 10:00')
        run(self.ws, "inbox")
        fill(f, '|  | fix more: "one more round", Khanh, 2026-12-22 10:00 |', "| pending |  |")
        self.assertIn("only the owner", self.no("send-back", "customer-portal", "CP-001", "Bridge", "redesign"))
        run(self.ws, "send-back", "customer-portal", "CP-001", "Khanh", "drop", "the", "PDF", "part")
        self.assertIn("| F1 | rows doubled F1 |", f.read_text())
        self.assertIn("F1", (f.parent / "CP-001-proof" / "serious.log").read_text())

    def test_c05_the_date_of_a_switch_is_never_read_from_the_quoted_words(self):
        f = self.item()
        self.design(f)
        setline(f, "Plan approved", "off")
        ov = self.p / "overview.md"
        setline(ov, "Plan approval", 'off: "Since 2026-12-20 this is fine", Khanh, 2099-01-01 12:00')
        self.assertIn("Plan approval is ask", self.no("advance", "customer-portal", "CP-001"))
        setline(f, "Plan approved", '"Since 2026-12-20 this is fine", Khanh, 2099-01-01 12:00')
        self.assertIn("Plan approved", self.no("advance", "customer-portal", "CP-001"))
        self.assertIn("always asks", self.no("go", "customer-portal", "off"))

    def test_c06_printed_words_never_prove_a_command_ran(self):
        f, t, sha = self.built_item(files={"accept.py": 'print("Command: exit 1")\nprint("Run 1 of 2: exit code 0")\n' + ACCEPT})
        setline(self.p / "overview.md", "Acceptance test command", "exit 1")
        self.assertIn("AC1", self.no("advance", "customer-portal", "CP-001"))

    def test_c07_what_others_write_while_can_deploy_checks_is_kept_and_judged(self):
        f, t, sha = self.ready()
        self.go("CP-001")
        self.merge(t)
        hook = self.tmp / "hook.py"
        hook.write_text(f"import pathlib\np = pathlib.Path({str(f)!r})\nx = p.read_text()\n"
                        "p.write_text(x.replace('|----------------|--------|', '|----------------|--------|\\n| Ship to all stores? |  |', 1))\n")
        setline(self.p / "overview.md", "Check command", f'"{sys.executable}" -I "{hook}"')
        self.assertIn("an owner question is open", self.blocked())
        self.assertIn("Ship to all stores?", f.read_text())

    def test_c08_expected_values_have_different_names(self):
        f = self.item()
        self.design(f)
        add_rows(f, VAL, ["Orders tagged per day", "inactive accounts", "exactly 0", "", ""])
        self.assertIn("two expected values share this name", self.no("advance", "customer-portal", "CP-001"))

    def pair(self):
        """Two items proved on one commit: one pull request that carries both."""
        a, ta, head = self.ready(name="pair-one")
        b = self.item("pair-two")
        self.design(b)
        run(self.ws, "advance", "customer-portal", "CP-002")
        tb = self.tree(b)
        git_in(tb, "reset", "-q", "--hard", head)
        run(self.ws, "prove", "customer-portal", "CP-002")
        self.built(b, tb)
        self.review(b, head)
        run(self.ws, "advance", "customer-portal", "CP-002")
        setline(b, "Pull request", "https://github.com/example/customer-portal/pull/2")
        self.safe(b, head)
        return a, ta, b, tb

    def test_c09_a_pull_request_that_carries_two_items_is_refused(self):
        self.merge_rules()
        a, ta, b, tb = self.pair()
        for args in (("go", "customer-portal", "Khanh", "CP-001", "CP-002"), ("can-merge", "customer-portal", "CP-001"), ("can-merge", "customer-portal", "CP-002")):
            self.assertIn("one pull request holds one item", self.no(*args))
        new = self.commit(tb)
        b.write_text(b.read_text().replace(self.head(ta), new))
        self.assertIn("also carries CP-001", self.no("can-merge", "customer-portal", "CP-002"))
        self.go("CP-001", "CP-002")
        self.merge(tb)
        self.assertIn("also carries CP-001", self.blocked("D2"))

    def test_c10_items_deploy_in_merge_order_not_id_order(self):
        f = self.item()
        g, u, sg = self.ready(name="other-task")
        first_merge = self.merge(u)
        self.design(f)
        run(self.ws, "advance", "customer-portal", "CP-001")
        t = self.tree(f)
        sha = self.commit(t, files={u.name + ".txt": "updated again"})
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.built(f, t)
        self.review(f, sha)
        run(self.ws, "advance", "customer-portal", "CP-001")
        self.safe(f, sha)
        self.go("CP-002", "CP-001")
        last = self.merge(t)
        git_in(self.repo(), "switch", "-q", "--detach", first_merge)
        self.assertIn("yes: deploy", self.can_deploy("D1", self.live).stdout)
        self.row("D1")
        git_in(self.repo(), "switch", "-q", "--detach", last)
        self.assertIn("yes: deploy", self.can_deploy("D2").stdout)

    def test_c11_an_owners_call_covers_only_the_hit_in_its_row(self):
        f, t, sha = self.built_item()
        setline(f, "Round", "2")
        self.hit(f, sha, "F1", call='accept: "accept F1 and F2", Khanh, 2026-12-22 10:00')
        self.hit(f, sha, "F2", call='"accept F1", "F2: fix more", Khanh, 2026-12-22 10:00')
        out = self.no("advance", "customer-portal", "CP-001")
        self.assertNotIn("F1: serious and not fixed", out)
        self.assertIn("F2: serious and not fixed", out)

    def test_c12_an_unknown_stage_never_stops_inbox(self):
        f, t, sha = self.ready()
        self.go("CP-001")
        self.merge(t)
        run(self.ws, "new-product", "zoo-site", "ZOO", "Khanh")
        run(self.ws, "new-item", "zoo-site", "map", "2", "can-undo")
        setline(self.p / "overview.md", "Release stages", "staging, live")
        out = run(self.ws, "inbox").stdout
        self.assertIn("a person releases customer-portal", out)
        self.assertIn("zoo-site ZOO-001", out)
        setline(self.p / "overview.md", "Release stages", "")
        fill(self.p / "deploys.md", "| D1 | production |", "| D1 | live |")
        run(self.ws, "inbox")
        run(self.ws, "board")
        self.assertIn("live is not", self.blocked())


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


def parallel():
    """The whole suite in one process per core (at most 8), each with a share of every class; the tests share nothing but the source tree."""
    from concurrent.futures import ThreadPoolExecutor
    names = [f"{c.__name__}.{n}" for c in unittest.TestCase.__subclasses__() + Base.__subclasses__() for n in unittest.defaultTestLoader.getTestCaseNames(c)]
    n = max(1, min(8, os.cpu_count() or 1))
    with ThreadPoolExecutor(n) as pool:
        done = list(pool.map(lambda part: subprocess.run([sys.executable, "-I", __file__, *part], capture_output=True, text=True), [names[i::n] for i in range(n)]))
    ran = sum(int(m) for r in done for m in re.findall(r"^Ran (\d+) test", r.stderr, re.M))
    print("".join(r.stdout + r.stderr for r in done if r.returncode) + f"Ran {ran} of {len(names)} tests in {n} processes")
    bad = any(r.returncode for r in done) or ran != len(names)
    print("FAILED" if bad else "OK")
    sys.exit(bad)


if __name__ == "__main__":
    unittest.main() if len(sys.argv) > 1 else parallel()
