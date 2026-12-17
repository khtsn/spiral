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
        shutil.rmtree(self.tmp)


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


def first(folder):
    """The one item in a folder, skipping .keep and other dotfiles."""
    return next(x for x in sorted(folder.iterdir()) if not x.name.startswith("."))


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
