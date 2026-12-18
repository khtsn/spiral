import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent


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


def fill(path, old, new):
    t = path.read_text()
    assert old in t, (path, old)
    path.write_text(t.replace(old, new, 1))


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
        shutil.copytree(SRC, self.ws, ignore=shutil.ignore_patterns("archive", "products", "__pycache__", ".git"))
        for old in (SRC / "archive").iterdir() if (SRC / "archive").exists() else []:
            (self.ws / "archive" / old.name).mkdir(parents=True)
        (self.ws / "products").mkdir()
        (self.ws / "products" / ".keep").write_text("")  # as in a fresh clone; no command may treat it as a product
        run(self.ws, "new-product", "customer-portal", "CP", "Khanh")
        self.p = self.ws / "products" / "customer-portal"

    def tearDown(self):
        def writable(func, path, *_):
            os.chmod(path, 0o700)
            func(path)
        shutil.rmtree(self.tmp, **({"onexc": writable} if sys.version_info >= (3, 12) else {"onerror": writable}))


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
        for args in (("new-product", "da-nang", "DN", owner), ("check",)):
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

    def test_cycle_stages_need_proof(self):
        run(self.ws, "new-cycle", "customer-portal", "export-csv")
        d = first(self.p / "cycles")
        r = run(self.ws, "advance", "customer-portal", "CP-C001", ok=False)
        self.assertIn("Reviewed and approved", r.stdout)
        fill(d / "test-plan.md", "- [ ] Reviewed and approved", "- [x] Reviewed and approved")
        self.assertIn("plan -> risk", run(self.ws, "advance", "customer-portal", "CP-C001").stdout)
        self.assertNotEqual(run(self.ws, "advance", "customer-portal", "CP-C001", ok=False).returncode, 0)
        fill(d / "cycle.md", "- Review decision: go ahead / change the plan / drop", "- Review decision: go ahead")
        run(self.ws, "advance", "customer-portal", "CP-C001")
        r = run(self.ws, "advance", "customer-portal", "CP-C001", ok=False)
        self.assertIn("no test cases", r.stdout)

    def test_build_gate_reads_first_test_row(self):
        run(self.ws, "new-cycle", "customer-portal", "export-csv")
        d = first(self.p / "cycles")
        fill(d / "cycle.md", "- Stage: plan", "- Stage: build")
        sep = "|----|-------|-----------------------------------|-------|------|------|----------------------|"
        fill(d / "test-plan.md", sep, sep + "\n| CP-1 | acceptance | export | a cycle | export | a file | red |\n| CP-2 | unit | rows | rows | export | all rows | green |")
        r = run(self.ws, "advance", "customer-portal", "CP-C001", ok=False)
        self.assertIn("still red: CP-1", r.stdout)
        fill(d / "test-plan.md", "| a file | red |", "| a file | green |")
        self.assertIn("build -> verify", run(self.ws, "advance", "customer-portal", "CP-C001").stdout)

    def test_build_gate_accepts_one_row_test_plan(self):
        run(self.ws, "new-cycle", "customer-portal", "export-csv")
        d = first(self.p / "cycles")
        fill(d / "cycle.md", "- Stage: plan", "- Stage: build")
        sep = "|----|-------|-----------------------------------|-------|------|------|----------------------|"
        fill(d / "test-plan.md", sep, sep + "\n| CP-1 | acceptance | export | a cycle | export | a file | green |")
        self.assertIn("build -> verify", run(self.ws, "advance", "customer-portal", "CP-C001").stdout)

    def test_build_gate_passes_only_green_statuses(self):
        run(self.ws, "new-cycle", "customer-portal", "export-csv")
        d = first(self.p / "cycles")
        fill(d / "cycle.md", "- Stage: plan", "- Stage: build")
        sep = "|----|-------|-----------------------------------|-------|------|------|----------------------|"
        fill(d / "test-plan.md", sep, sep + "\n| CP-1 | unit | a | b | c | d | green, restored |\n| CP-2 | unit | a | b | c | d | not run |"
                                            "\n| CP-3 | unit | a | b | c | d | |\n| CP-4 | unit | a | b | c | d | covered by CP-1, green |")
        r = run(self.ws, "advance", "customer-portal", "CP-C001", ok=False)
        self.assertIn("not green: CP-2 (not run), CP-3 (empty), CP-4 (covered by CP-1, green)", r.stdout)
        self.assertNotIn("CP-1 (", r.stdout)
        self.assertNotIn("still red", r.stdout)
        fill(d / "test-plan.md", "| not run |", "| green |")
        fill(d / "test-plan.md", "| d | |", "| d | Green |")
        fill(d / "test-plan.md", "| covered by CP-1, green |", "| green |")
        self.assertIn("build -> verify", run(self.ws, "advance", "customer-portal", "CP-C001").stdout)

    def test_board_shows_first_risk(self):
        sep = "|----|------|------------------|--------------|-------|-------|------------|--------|--------------|--------------|"
        fill(self.p / "risk-register.md", sep, sep + "\n| R1 | data loss | 3 | 5 | 15 | Khanh | backups | open | C001 | |")
        run(self.ws, "board")
        self.assertIn("R1 data loss (15)", (self.ws / "portfolio.md").read_text())

    def test_gate_needs_signature_and_shows_in_inbox(self):
        run(self.ws, "new-cycle", "customer-portal", "export-csv")
        d = first(self.p / "cycles")
        fill(d / "cycle.md", "- Stage: plan", "- Stage: gate")
        fill(d / "eval-report.md", "- Result: pass / pass with conditions / fail", "- Result: pass")
        self.assertIn("sign the eval gate", run(self.ws, "inbox").stdout)
        r = run(self.ws, "advance", "customer-portal", "CP-C001", ok=False)
        self.assertIn("Signed off by", r.stdout)
        fill(d / "eval-report.md", "- Signed off by (a person):", "- Signed off by (a person): Khanh")
        self.assertIn("gate -> release", run(self.ws, "advance", "customer-portal", "CP-C001").stdout)

    def release_cycle(self, outcome):
        run(self.ws, "new-cycle", "customer-portal", "export-csv")
        d = first(self.p / "cycles")
        fill(d / "cycle.md", "- Stage: plan", "- Stage: release")
        fill(d / "release.md", "- Released to everyone / rolled back (incident ID):", f"- Released to everyone / rolled back (incident ID): {outcome}")
        return d / "release.md"

    def test_release_gate_needs_rollback_flag_and_final_go(self):
        rel = self.release_cycle("yes")
        r = run(self.ws, "advance", "customer-portal", "CP-C001", ok=False)
        self.assertIn("stays at release", r.stdout)
        self.assertIn("Rollback tried", r.stdout)
        self.assertIn("Flag or rollout method", r.stdout)
        self.assertIn("4 Everyone", r.stdout)
        fill(rel, "- Flag or rollout method:", "- Flag or rollout method: none")
        fill(rel, "- Rollback tried outside production (date, result):", "- Rollback tried outside production (date, result): no")
        fill(rel, "| 4 Everyone | | |", "| 4 Everyone | 2026-12-20 | Khanh |")
        r = run(self.ws, "advance", "customer-portal", "CP-C001", ok=False)
        self.assertIn("Rollback tried", r.stdout)
        self.assertNotIn("Flag or rollout method", r.stdout)
        self.assertNotIn("4 Everyone", r.stdout)
        fill(rel, "(date, result): no", "(date, result): 2026-12-19, flag off / on in staging, old export came back")
        self.assertIn("release -> review", run(self.ws, "advance", "customer-portal", "CP-C001").stdout)

    def test_release_gate_rolled_back_needs_go_on_stage_reached(self):
        rel = self.release_cycle("rolled back (CP-INC-001)")
        fill(rel, "- Flag or rollout method:", "- Flag or rollout method: flag export_csv")
        fill(rel, "- Rollback tried outside production (date, result):", "- Rollback tried outside production (date, result): 2026-12-19, ok")
        fill(rel, "| 1 Team | | |", "| 1 Team | 2026-12-19 | Khanh |")
        fill(rel, "| 2 Small | |", "| 2 Small | 2026-12-20 |")
        r = run(self.ws, "advance", "customer-portal", "CP-C001", ok=False)
        self.assertIn("2 Small", r.stdout)
        self.assertNotIn("4 Everyone", r.stdout)
        fill(rel, "| 2 Small | 2026-12-20 | |", "| 2 Small | 2026-12-20 | Khanh |")
        self.assertIn("release -> review", run(self.ws, "advance", "customer-portal", "CP-C001").stdout)

    def test_board_builds_tables(self):
        run(self.ws, "new-cycle", "customer-portal", "export-csv")
        run(self.ws, "new-incident", "customer-portal", "login-loop")
        run(self.ws, "board")
        port = (self.ws / "portfolio.md").read_text()
        self.assertIn("CP-C001 plan", port)
        self.assertIn("CP-INC-001", port)
        self.assertIn("CP-C001", (self.p / "backlog.md").read_text())
        self.assertIn("incident open", run(self.ws, "inbox").stdout)

    def test_board_writes_forward_slash_paths(self):
        run(self.ws, "new-cycle", "customer-portal", "export-csv")
        run(self.ws, "new-incident", "customer-portal", "login-loop")
        run(self.ws, "board")
        backlog = (self.p / "backlog.md").read_text()
        self.assertIn("`products/customer-portal/cycles/", backlog)
        self.assertNotIn("\\", backlog)
        run(self.ws, "check")

    def test_check_catches_bad_effort_units(self):
        run(self.ws, "new-cycle", "customer-portal", "export-csv")
        d = first(self.p / "cycles")
        fill(d / "cycle.md", "|-----|------|-------|-------|--------|-------|", "|-----|------|-------|-------|--------|-------|\n| 1 | build | Claude | Opus 5.5 | high | 5 |\n| 2 | review | Claude | Opus 5.5 | low | 1 |")
        r = run(self.ws, "check", ok=False)
        self.assertIn("effort log row '1'", r.stdout)
        self.assertNotIn("effort log row '2'", r.stdout)

    def test_process_eval_scoring(self):
        cases = json.loads((self.ws / "shared/process-evals/cases.json").read_text())
        good = self.tmp / "good.json"
        good.write_text(json.dumps({c["id"]: c["expect"] for c in cases}))
        run(self.ws, "process-eval", "score", str(good))
        bad = self.tmp / "bad.json"
        bad.write_text(json.dumps({c["id"]: {"route": "fast-lane"} for c in cases}))
        self.assertNotEqual(run(self.ws, "process-eval", "score", str(bad), ok=False).returncode, 0)


class FastLane(Base):
    def item(self, kind):
        run(self.ws, "new-fast-lane", "customer-portal", "fix-total")
        f = first(self.p / "fast-lane")
        fill(f, "- Type: bug fix / clarify requirement / small task / wording", f"- Type: {kind}")
        fill(f, "- [ ] Estimate is 3 points or less", "- [x] Estimate is 3 points or less")
        return f

    def advance(self, ok=True):
        return run(self.ws, "advance", "customer-portal", "CP-001", ok=ok).stdout

    def test_bug_fix_needs_failing_test_and_proof_not_person_approved(self):
        f = self.item("bug fix")
        fill(f, "- [ ] Person approved", "- [x] Person approved")
        out = self.advance(ok=False)
        self.assertIn("stays at build", out)
        self.assertIn("Failing test added", out)
        self.assertIn("Test passes", out)
        self.assertIn("Bug no longer reproduces", out)
        fill(f, "- Failing test added (link):", "- Failing test added (link): https://example.test/pr/1")
        fill(f, "- [ ] Test passes", "- [x] Test passes")
        fill(f, "- [ ] Bug no longer reproduces", "- [x] Bug no longer reproduces")
        self.assertIn("build -> review", self.advance())
        out = self.advance(ok=False)
        self.assertIn("One person reviewed the change", out)
        self.assertIn("approve and merge", run(self.ws, "inbox").stdout)
        fill(f, "- [ ] One person reviewed the change", "- [x] One person reviewed the change")
        self.assertIn("review -> done", self.advance())

    def test_small_task_needs_code_boxes_then_person(self):
        f = self.item("small task (intake CP-IN-001)")
        out = self.advance(ok=False)
        for box in ("Unit test written first", "Existing unit and integration tests still pass", "Comment review run on the diff"):
            self.assertIn(box, out)
        for box in ("Unit test written first", "Existing unit and integration tests still pass", "Comment review run on the diff"):
            fill(f, f"- [ ] {box}", f"- [x] {box}")
        self.assertIn("build -> review", self.advance())
        out = self.advance(ok=False)
        self.assertIn("Person approved", out)
        self.assertIn("Unslop lint passes", out)
        fill(f, "- [ ] Person approved", "- [x] Person approved")
        fill(f, "- [ ] Unslop lint passes", "- [x] Unslop lint passes")
        self.assertIn("review -> done", self.advance())

    def test_wording_needs_draft_then_person(self):
        f = self.item("wording")
        self.assertIn("Draft", self.advance(ok=False))
        fill(f, "- Draft (by agent):", "- Draft (by agent): new button label")
        self.assertIn("build -> review", self.advance())
        fill(f, "- [ ] Person approved", "- [x] Person approved")
        self.assertIn("Unslop lint passes", self.advance(ok=False))
        fill(f, "- [ ] Unslop lint passes", "- [x] Unslop lint passes")
        self.assertIn("review -> done", self.advance())

    def test_clarify_requirement_needs_decision_then_log(self):
        f = self.item("clarify requirement")
        self.assertIn("Decision and why", self.advance(ok=False))
        fill(f, "- Decision and why:", "- Decision and why: totals include tax, the owner chose it")
        self.assertIn("build -> review", self.advance())
        self.assertIn("Logged in decision-log.md", self.advance(ok=False))
        fill(f, "- [ ] Logged in decision-log.md", "- [x] Logged in decision-log.md")
        self.assertIn("review -> done", self.advance())

    def test_unfilled_type_is_refused(self):
        run(self.ws, "new-fast-lane", "customer-portal", "fix-total")
        f = first(self.p / "fast-lane")
        fill(f, "- [ ] Estimate is 3 points or less", "- [x] Estimate is 3 points or less")
        self.assertIn("Type:", self.advance(ok=False))

    def test_review_rechecks_build_boxes(self):
        f = self.item("bug fix")
        fill(f, "- Stage: build", "- Stage: review")
        fill(f, "- [ ] One person reviewed the change", "- [x] One person reviewed the change")
        out = self.advance(ok=False)
        self.assertIn("stays at review", out)
        self.assertIn("Test passes", out)


def first(folder):
    """The one item in a folder, skipping .keep and other dotfiles."""
    return next(x for x in sorted(folder.iterdir()) if not x.name.startswith("."))


LANE = ["Estimate is 5 to 8 points", "Easy to undo, behind a flag or a revert", "Touches no money, payments or billing",
        "Touches no personal or sensitive data", "Touches no security setting", "No large user reach",
        "Stays inside one area of the product", "A new feature or a change to one, not a bug fix"]

ACCEPT = """import os, sys
c = os.environ["SPIRAL_CRITERION"]
fail = os.environ.get("FAIL_" + c) or open("fail.txt").read().split().count(c)
print("criterion", c, "commit", os.environ["SPIRAL_COMMIT"])
if c == "AC1" and not fail:
    open(os.environ["SPIRAL_PROOF_FILE"], "wb").write(b"png")
sys.exit(1 if fail else 0)
"""


def git_in(path, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=path, check=True, capture_output=True)


class SimpleHelpers:
    def routed_intake(self, name="bulk-tags", points=5, untick=None, lane="simple"):
        run(self.ws, "new-intake", "customer-portal", name)
        f = sorted((self.p / "intake").glob(f"*-{name}.md"))[-1]
        fill(f, "Points (higher):", f"Points (higher): {points}")
        fill(f, "- Lane (fast lane, simple, full cycle or split):", f"- Lane (fast lane, simple, full cycle or split): {lane}")
        fill(f, "- Final score:", "- Final score: 2")
        for line in LANE:
            if line != untick:
                fill(f, f"- [ ] {line}", f"- [x] {line}")
        fill(f, "- Ticked by (a person):", "- Ticked by (a person): Khanh")
        fill(f, "- [ ] Owner confirmed the route", "- [x] Owner confirmed the route")
        return f

    def simple_item(self, name="bulk-tags"):
        self.routed_intake(name)
        run(self.ws, "new-simple", "customer-portal", name)
        return sorted((self.p / "simple").glob(f"*-{name}.md"))[-1]

    def criteria(self, f, rows=2, approve=True):
        sep = "|----|---------------------------------|------------|------------|--------|--------|"
        lines = [("AC1", "Given a list, When the user tags rows, Then the tags show", "screenshot"),
                 ("AC2", "Given tags, When the API is called, Then it returns them", "output"),
                 ("AC3", "Given no tags, When the page opens, Then it says none", "output"),
                 ("AC4", "Given many tags, When the page opens, Then it pages them", "output"),
                 ("AC5", "Given a tag, When it is removed, Then it goes", "output"),
                 ("AC6", "Given a tag, When it is renamed, Then the name changes", "output"),
                 ("AC7", "Given a tag, When it is shared, Then others see it", "output")][:rows]
        fill(f, sep, sep + "".join(f"\n| {i} | {c} | {k} | | | |" for i, c, k in lines))
        if approve:
            fill(f, "- [ ] Criteria approved", "- [x] Criteria approved")
            fill(f, "- Criteria approved by (a person):", "- Criteria approved by (a person): Khanh")

    def tree(self, f, where=None):
        """A product worktree with the acceptance tests committed, where checkout would put it unless where is given."""
        name = f.stem.split("-", 5)[5]
        t = where or self.tmp / "worktrees" / "customer-portal" / f"CP-001-{name}"
        t.mkdir(parents=True)
        (t / "accept.py").write_text(ACCEPT)
        (t / "fail.txt").write_text("")
        git_in(t, "init", "-q")
        git_in(t, "add", ".")
        git_in(t, "commit", "-q", "-m", "first")
        fill(self.p / "overview.md", "see process/simple-lane.md):", f'see process/simple-lane.md): "{sys.executable}" -I accept.py')
        return t

    def commit(self, t, fail=""):
        (t / "fail.txt").write_text(fail)
        git_in(t, "commit", "-q", "--allow-empty", "-am", "change")
        return subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], cwd=t, capture_output=True, text=True).stdout.strip()

    def head(self, t):
        return subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], cwd=t, capture_output=True, text=True).stdout.strip()

    def at(self, f, stage):
        t = f.read_text()
        f.write_text(t.replace("- Stage: intake", f"- Stage: {stage}", 1))

    def review(self, f, commit, reviewer="Codex, gpt-6.3-astra", rows=""):
        r = f.parent / "CP-001-proof" / "review.md"
        t = (self.ws / "templates" / "simple-review.md").read_text()
        t = t.replace("- Reviewer (agent, model, effort and fast mode):", f"- Reviewer (agent, model, effort and fast mode): {reviewer}")
        t = t.replace("- Commit reviewed:", f"- Commit reviewed: {commit}")
        r.write_text(t.rstrip() + "\n" + rows)


class SimpleLane(SimpleHelpers, Base):
    def test_new_simple_only_from_routed_intake(self):
        run(self.ws, "new-intake", "customer-portal", "bulk-tags")
        r = run(self.ws, "new-simple", "customer-portal", "bulk-tags", ok=False)
        self.assertIn("routed to the simple lane", r.stdout)
        self.assertFalse(list((self.p / "simple").glob("*.md")))
        self.routed_intake("dark-tags", untick="Touches no personal or sensitive data")
        r = run(self.ws, "new-simple", "customer-portal", "dark-tags", ok=False)
        self.assertIn("Touches no personal or sensitive data", r.stdout)
        self.routed_intake("big-tags", points=13)
        self.assertIn("5 to 8 points", run(self.ws, "new-simple", "customer-portal", "big-tags", ok=False).stdout)
        self.routed_intake("fast-tags", lane="fast lane")
        self.assertIn("routed to the simple lane", run(self.ws, "new-simple", "customer-portal", "fast-tags", ok=False).stdout)
        f = self.simple_item("ok-tags")
        self.assertRegex(f.name, r"^\d{4}-\d\d-\d\d-CP-001-ok-tags\.md$")
        t = f.read_text()
        self.assertIn("- Stage: intake", t)
        self.assertIn("- From intake: CP-IN-005", t)
        self.assertIn("- Points (5 or 8, from the intake): 5", t)
        self.assertIn("- Ticked by (a person): Khanh", t)
        for line in LANE:
            self.assertIn(f"- [x] {line}", t)
        run(self.ws, "check")
        self.assertIn("already", run(self.ws, "new-simple", "customer-portal", "ok-tags", ok=False).stdout)
        run(self.ws, "new-fast-lane", "customer-portal", "typo")
        self.assertTrue(list((self.p / "fast-lane").glob("*-CP-002-typo.md")))

    def test_new_simple_refuses_a_bug_fix(self):
        line = "A new feature or a change to one, not a bug fix"
        self.routed_intake("fix-tags", untick=line)
        self.assertIn(line, run(self.ws, "new-simple", "customer-portal", "fix-tags", ok=False).stdout)
        self.assertFalse(list((self.p / "simple").glob("*.md")))

    def test_intake_needs_approved_criteria(self):
        f = self.simple_item()
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False)
        self.assertIn("2 to 6", r.stdout)
        self.criteria(f, rows=1)
        self.assertIn("2 to 6", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)
        f.write_text(f.read_text().replace("| AC1 |", "| AC0 |"))
        self.criteria(f, rows=7, approve=False)
        self.assertIn("2 to 6", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)

    def test_intake_criteria_shape_and_approval(self):
        f = self.simple_item()
        self.criteria(f, approve=False)
        self.assertIn("approve the acceptance criteria", run(self.ws, "inbox").stdout)
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False)
        self.assertIn("Criteria approved", r.stdout)
        fill(f, "- [ ] Criteria approved", "- [x] Criteria approved")
        fill(f, "- Criteria approved by (a person):", "- Criteria approved by (a person): Khanh")
        fill(f, "Then it returns them", "it returns them")
        self.assertIn("AC2: Given / When / Then", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)
        fill(f, "it returns them | output", "Then it returns them | video")
        self.assertIn("AC2: proof kind", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)
        fill(f, "| video |", "| output |")
        self.assertIn("intake -> build", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        self.assertIn("Builder", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)
        fill(f, "fast mode from process/3-delegate.md):", "fast mode from process/3-delegate.md): Claude, Opus 5.5 fast, xhigh")
        self.assertIn("build -> prove", run(self.ws, "advance", "customer-portal", "CP-001").stdout)

    def test_prove_records_commit_and_proof_files(self):
        f = self.simple_item()
        self.criteria(f)
        t = self.tree(f)
        self.assertIn("advance", run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout)
        self.at(f, "prove")
        sha = self.commit(t)
        out = run(self.ws, "prove", "customer-portal", "CP-001").stdout
        self.assertIn("AC1 pass", out)
        proof = f.parent / "CP-001-proof"
        self.assertTrue((proof / "AC1.png").exists())
        self.assertIn(sha, (proof / "AC2.log").read_text())
        self.assertTrue((proof / "review.md").exists())
        text = f.read_text()
        self.assertIn(f"| AC1 | Given a list, When the user tags rows, Then the tags show | screenshot | CP-001-proof/AC1.png | pass | {sha} |", text)
        self.assertIn(f"| AC2 | Given tags, When the API is called, Then it returns them | output | CP-001-proof/AC2.log | pass | {sha} |", text)
        self.assertIn(f"| {sha} | AC2 | pass |", text)
        run(self.ws, "check")
        (t / "dirty.txt").write_text("x")
        self.assertIn("uncommitted", run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout)

    def test_prove_fails_screenshot_not_made(self):
        f = self.simple_item()
        self.criteria(f)
        t = self.tree(f)
        self.at(f, "prove")
        self.commit(t)
        run(self.ws, "prove", "customer-portal", "CP-001")
        (t / "accept.py").write_text(ACCEPT.replace('if c == "AC1" and not fail:', "if False:"))
        self.commit(t)
        out = run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("AC1 fail", out)
        self.assertIn("no screenshot", out)
        self.assertFalse((f.parent / "CP-001-proof" / "AC1.png").exists())

    def test_prove_to_look_needs_review_on_current_commit(self):
        f = self.simple_item()
        self.criteria(f)
        fill(f, "fast mode from process/3-delegate.md):", "fast mode from process/3-delegate.md): Claude, Opus 5.5 fast, xhigh")
        t = self.tree(f)
        self.at(f, "prove")
        old = self.commit(t)
        run(self.ws, "prove", "customer-portal", "CP-001")
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False)
        self.assertIn("review.md", r.stdout)
        self.assertIn("Actual points", r.stdout)
        fill(f, "- Actual points (after the build, filled by the builder):", "- Actual points (after the build, filled by the builder): 5")
        self.review(f, old, reviewer="Claude, Fable 5.2")
        self.assertIn("other vendor", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)
        self.review(f, old, rows="| F1 | missing null check | tags.ts:4 | yes | no |\n| F2 | name | tags.ts:9 | no | no |\n")
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False)
        self.assertIn("F1", r.stdout)
        self.assertNotIn("F2", r.stdout)
        new = self.commit(t, fail="")
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False)
        self.assertIn("run prove again", r.stdout)
        run(self.ws, "prove", "customer-portal", "CP-001")
        fill(f.parent / "CP-001-proof" / "review.md", "| yes | no |", "| yes | yes |")
        self.assertIn("commit reviewed", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)
        fill(f.parent / "CP-001-proof" / "review.md", f"- Commit reviewed: {old}", f"- Commit reviewed: {new}")
        self.assertIn("prove -> look", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        self.assertIn("check each criterion against its proof", run(self.ws, "inbox").stdout)
        self.assertIn("person's name", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)
        fill(f, "- Looked at and merged by (a person):", "- Looked at and merged by (a person): Khanh")
        self.assertIn("look -> ship", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        self.assertIn("turn the flag off once", run(self.ws, "inbox").stdout)
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False)
        self.assertIn("Rollback tried", r.stdout)
        fill(f, "- [ ] Rollback tried", "- [x] Rollback tried")
        fill(f, "- Flag on for everyone (date):", "- Flag on for everyone (date): 2026-12-18")
        self.assertIn("ship -> done", run(self.ws, "advance", "customer-portal", "CP-001").stdout)
        self.assertRegex(f.read_text(), r"- Total units: 0 of 10\b")

    def test_failed_twice_means_escalate(self):
        f = self.simple_item()
        self.criteria(f)
        t = self.tree(f)
        self.at(f, "prove")
        self.commit(t, fail="AC2")
        self.assertIn("AC2 fail", run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout)
        self.assertNotIn("escalate", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)
        self.commit(t, fail="")
        self.assertIn("AC2 pass", run(self.ws, "prove", "customer-portal", "CP-001").stdout)
        self.commit(t, fail="AC2")
        run(self.ws, "prove", "customer-portal", "CP-001", ok=False)
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False)
        self.assertIn("AC2 failed twice", r.stdout)
        self.assertIn("escalate customer-portal CP-001", r.stdout)

    def test_rerun_on_one_commit_still_counts(self):
        f = self.simple_item()
        self.criteria(f)
        t = self.tree(f)
        self.at(f, "prove")
        self.commit(t, fail="AC2")
        run(self.ws, "prove", "customer-portal", "CP-001", ok=False)
        run(self.ws, "prove", "customer-portal", "CP-001", ok=False)
        self.assertIn("AC2 failed twice", run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout)

    def test_unclear_blocking_counts_as_blocking(self):
        f = self.simple_item()
        self.criteria(f)
        fill(f, "fast mode from process/3-delegate.md):", "fast mode from process/3-delegate.md): Codex, gpt-6.3-astra")
        fill(f, "- Actual points (after the build, filled by the builder):", "- Actual points (after the build, filled by the builder): 5")
        t = self.tree(f)
        self.at(f, "prove")
        sha = self.commit(t)
        run(self.ws, "prove", "customer-portal", "CP-001")
        self.review(f, sha, reviewer="Claude, Opus 5.5 fast, high", rows="| F1 | race | a.ts:1 | blocking | |\n| F2 | typo | a.ts:2 | | no |\n| F3 | name | a.ts:3 | no | no |\n")
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("F1, F2", r)
        self.assertNotIn("F3", r)

    def test_orca_worktree_is_named_on_advance(self):
        f = self.simple_item()
        self.criteria(f)
        fill(f, "fast mode from process/3-delegate.md):", "fast mode from process/3-delegate.md): Claude, Opus 5.5 fast, xhigh")
        fill(f, "- Actual points (after the build, filled by the builder):", "- Actual points (after the build, filled by the builder): 5")
        orca = self.tmp / "orca" / "feat-CP-001-bulk-tags"
        t = self.tree(f, where=orca)
        self.at(f, "prove")
        sha = self.commit(t)
        self.assertIn("No worktree", run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout)
        run(self.ws, "prove", "customer-portal", "CP-001", str(orca))
        self.review(f, sha)
        r = run(self.ws, "advance", "customer-portal", "CP-001", ok=False).stdout
        self.assertIn("pass the worktree", r)
        self.commit(t)
        self.assertIn("run prove again", run(self.ws, "advance", "customer-portal", "CP-001", str(orca), ok=False).stdout)
        run(self.ws, "prove", "customer-portal", "CP-001", str(orca))
        self.review(f, self.head(t))
        self.assertIn("prove -> look", run(self.ws, "advance", "customer-portal", "CP-001", str(orca)).stdout)
        fill(f, "- Looked at and merged by (a person):", "- Looked at and merged by (a person): Khanh")
        shutil.rmtree(orca, ignore_errors=True)
        self.assertIn("look -> ship", run(self.ws, "advance", "customer-portal", "CP-001").stdout)

    def test_escalate_carries_file_and_proof_to_a_cycle(self):
        f = self.simple_item()
        self.criteria(f)
        t = self.tree(f)
        self.at(f, "prove")
        self.commit(t)
        run(self.ws, "prove", "customer-portal", "CP-001")
        el = "|-----|------|-------|-------|--------|-------|"
        fill(f, el, el + "\n| 1 | build | Claude | Opus 5.5 fast | xhigh | 5 |")
        out = run(self.ws, "escalate", "customer-portal", "CP-001").stdout
        self.assertIn("CP-C001", out)
        self.assertFalse(f.exists())
        d = first(self.p / "cycles")
        self.assertTrue((d / f.name).exists())
        self.assertTrue((d / "CP-001-proof" / "AC1.png").exists())
        self.assertIn("- Stage: closed", (d / f.name).read_text())
        cyc = (d / "cycle.md").read_text()
        self.assertIn("- Escalated from: CP-001", cyc)
        self.assertIn("| CP-001 run 1 | build | Claude | Opus 5.5 fast | xhigh | 5 |", cyc)
        run(self.ws, "check")
        run(self.ws, "board")
        self.assertNotIn("| CP-001 |", (self.p / "backlog.md").read_text())
        self.assertIn("No item CP-001", run(self.ws, "escalate", "customer-portal", "CP-001", ok=False).stdout)

    def test_check_flags_points_and_unticked_lane_check(self):
        f = self.simple_item()
        run(self.ws, "check")
        fill(f, "- Points (5 or 8, from the intake): 5", "- Points (5 or 8, from the intake): 13")
        self.assertIn("over 8 points", run(self.ws, "check", ok=False).stdout)
        fill(f, "from the intake): 13", "from the intake): 8")
        fill(f, "- [x] Touches no security setting", "- [ ] Touches no security setting")
        self.assertIn("lane check not ticked: Touches no security setting", run(self.ws, "check", ok=False).stdout)

    def test_board_inbox_and_budget(self):
        f = self.simple_item()
        run(self.ws, "board")
        self.assertIn("| CP-001 | simple | intake |", (self.p / "backlog.md").read_text())
        self.assertIn("CP-001 intake", (self.ws / "portfolio.md").read_text())
        el = "|-----|------|-------|-------|--------|-------|"
        fill(f, el, el + "\n| 1 | build | Claude | Opus 5.5 fast | xhigh | 5 |\n| 2 | build | Claude | Opus 5.5 fast | xhigh | 5 |\n| 3 | review | Codex | gpt-6.3-astra | high | 3 |")
        run(self.ws, "check")
        self.assertIn("over the effort budget (13 of 10 units)", run(self.ws, "inbox").stdout)
        fill(f, "Over budget? (owner's yes if so):", "Over budget? (owner's yes if so): yes, Khanh")
        self.assertNotIn("effort budget", run(self.ws, "inbox").stdout)
        fill(f, "Over budget? (owner's yes if so): yes, Khanh", "Over budget? (owner's yes if so):")
        fill(self.p / "overview.md", "(effort units; empty means 10):", "(effort units; empty means 10): 20")
        self.assertNotIn("effort budget", run(self.ws, "inbox").stdout)
        fill(f, "| high | 3 |", "| high | 5 |")
        self.assertIn("effort log row '3'", run(self.ws, "check", ok=False).stdout)

    def test_cycle_over_budget_yes_is_read(self):
        run(self.ws, "new-cycle", "customer-portal", "export-csv")
        d = first(self.p / "cycles")
        fill(self.p / "overview.md", "- Effort budget per cycle (effort units, process/3-delegate.md):", "- Effort budget per cycle (effort units, process/3-delegate.md): 2")
        fill(d / "cycle.md", "|-----|------|-------|-------|--------|-------|", "|-----|------|-------|-------|--------|-------|\n| 1 | build | Claude | Opus 5.5 | high | 3 |")
        self.assertIn("over the effort budget", run(self.ws, "inbox").stdout)
        fill(d / "cycle.md", "Over budget? (owner's yes if so):", "Over budget? (owner's yes if so): yes, Khanh")
        self.assertNotIn("over the effort budget", run(self.ws, "inbox").stdout)

    def test_prove_needs_acceptance_command(self):
        f = self.simple_item()
        self.criteria(f)
        self.at(f, "prove")
        self.assertIn("Acceptance test command", run(self.ws, "prove", "customer-portal", "CP-001", ok=False).stdout)


class SimpleLaneLinear(SimpleHelpers, Base):
    def test_sync_includes_simple_items(self):
        srv = HTTPServer(("127.0.0.1", 0), FakeLinear)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            env = {"LINEAR_API_KEY": "test", "SPIRAL_LINEAR_TEST_URL": f"http://127.0.0.1:{srv.server_port}/"}
            fill(self.p / "overview.md", "- Linear team key (for example ENG):", "- Linear team key (for example ENG): ENG")
            self.simple_item()
            out = run(self.ws, "linear", "sync", env=env).stdout
            self.assertIn("would create  CP-001", out)
            run(self.ws, "linear", "sync", "--apply", env=env)
            self.assertIn("- Linear: ENG-", first(self.p / "simple").read_text())
        finally:
            srv.shutdown()
            srv.server_close()


class FakeLinear(BaseHTTPRequestHandler):
    created = []

    def log_message(self, *a):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        q = body["query"]
        if "teams(first" in q:
            data = {"teams": {"nodes": [{"id": "t1", "key": "ENG", "name": "Engineering"}]},
                    "projects": {"nodes": [{"id": "p1", "name": "customer-portal", "url": "https://linear.app/x/project/p1", "teams": {"nodes": [{"key": "ENG"}]}}]}}
        elif "workflowStates" in q:
            data = {"workflowStates": {"nodes": [{"id": "s1", "name": "Backlog", "type": "backlog", "position": 0},
                                                 {"id": "s2", "name": "In Progress", "type": "started", "position": 1},
                                                 {"id": "s3", "name": "Todo", "type": "unstarted", "position": 0}]}}
        elif "issueCreate" in q:
            FakeLinear.created.append(body["variables"]["in"])
            n = len(FakeLinear.created)
            data = {"issueCreate": {"success": True, "issue": {"id": f"uuid-{n}", "identifier": f"ENG-{n}", "url": f"https://linear.app/x/issue/ENG-{n}"}}}
        elif "issue(id" in q:
            data = {"issue": {"comments": {"nodes": [{"body": "Can we include refunds too?", "createdAt": "2026-12-17T01:00:00Z", "user": {"name": "Lan"}, "botActor": None}]}}}
        else:
            data = {"issueUpdate": {"success": True}, "commentCreate": {"success": True}}
        out = json.dumps({"data": data}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(out)


class Linear(Base):
    def setUp(self):
        super().setUp()
        self.srv = HTTPServer(("127.0.0.1", 0), FakeLinear)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.env = {"LINEAR_API_KEY": "test", "SPIRAL_LINEAR_TEST_URL": f"http://127.0.0.1:{self.srv.server_port}/"}

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        super().tearDown()

    def test_without_key(self):
        r = run(self.ws, "linear", "check", env={"LINEAR_API_KEY": ""}, ok=False)
        self.assertIn("not set up", r.stdout)

    def test_check_sync_pull(self):
        r = run(self.ws, "linear", "check", env=self.env, ok=False)
        self.assertIn("missing", r.stdout)
        fill(self.p / "overview.md", "- Linear team key (for example ENG):", "- Linear team key (for example ENG): ENG")
        self.assertIn("ready", run(self.ws, "linear", "check", env=self.env).stdout)
        run(self.ws, "new-intake", "customer-portal", "export-csv")
        self.assertIn("would create", run(self.ws, "linear", "sync", env=self.env).stdout)
        self.assertIn("-> ENG-", run(self.ws, "linear", "sync", "--apply", env=self.env).stdout)
        desc = FakeLinear.created[-1]["description"]
        self.assertIn("`products/customer-portal/intake/", desc)
        self.assertNotIn("\\", desc)
        f = first(self.p / "intake")
        self.assertIn("- Linear: ENG-", f.read_text())
        run(self.ws, "check")
        run(self.ws, "linear", "pull", env=self.env)
        self.assertIn("Lan: Can we include refunds too?", f.read_text())
        self.assertIn("unanswered Linear comments", run(self.ws, "inbox").stdout)
        iid = f.name.split("-", 3)[3].rsplit("-export", 1)[0]
        run(self.ws, "linear", "reply", "customer-portal", iid, "Refunds are out of scope for this item; I opened a new intake.", env=self.env)
        self.assertNotIn("unanswered Linear comments", run(self.ws, "inbox").stdout)
        self.assertIn("- Reply: Refunds", f.read_text())


if __name__ == "__main__":
    unittest.main()
