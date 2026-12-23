#!/usr/bin/env python3
"""Workspace helper. Run from the spiral/ folder: python3 -I tools/spiral.py <command> ...

Commands:
  new-product <slug> <CODE> <owner>       copy templates/product/ and add a portfolio line
  new-prototype <slug> <short-name> feature clear-goal no-money no-personal-data no-security
                                          next <CODE>-P-<n> prototype file; each word confirms one entry check line
  extend <slug> <ID> <owner>              one more time box for a prototype, granted by the product owner
  new-item <slug> <short-name> [points] [can-undo]
                                          next <CODE>-<n> item, at design; at build with 3 points or less and can-undo
  new-incident <slug> <short-name>        next <CODE>-INC-<n> incident file
  new-nightly <slug> [HH:MM]              nightly audit file (default 04:00)
  check                                   broken file references, unslop lint, naming, stages
  tools [task]                            which tools are installed, and which tasks they unblock
  checkout <slug> <ID> <short-name> [kind] clone if needed, then a worktree, branch and scratch folder for one task
  scratch                                 inside a worktree made by Orca or by hand: .scratch/ with inputs, scripts, outputs, ignored by git
  advance <slug> <ID> [worktree]          move a prototype, item, or 5.x cycle or fast lane item on, only if its proof is in place
  prove <slug> <ID> [worktree]            item at build: run the acceptance test command per criterion, scan the diff, record the commit
  go <slug> <owner> [stage] <ID> ...      record the release approval for one deploy (staging then production share one); a person's go
  go <slug> off [stage]                   covers exactly the items it names; off only when the product's switch allows it
  can-merge <slug> <ID> [worktree]        yes only when an agent may merge this item (process/1-item.md, Who merges)
  can-deploy <slug> <D#> [repo] [live]    yes only when the merged commit holds exactly the approved items, passes the check command
                                          and DevOps said safe; writes Commit and Checked at
  send-back <slug> <ID> <who> <why>       ship to build before a deploy, or build to design; clears what goes stale
  stop <slug> <ID> <who> <why>            end an item at design or build, or a 5.x cycle before release
  brief <role> [slug] [ID|D#] [second]    a role's rules (bridge, scout, maker, attacker, devops) and the item's facts, with full paths
  board                                   rebuild the portfolio status table and each backlog's open items from the files
  inbox                                   everything waiting on a person, riskiest first
  process-eval list | score <answers.json> sample requests with known right routes, to test the process itself
  cleanup [--apply]                       list (or with --apply remove) merged worktrees and their scratch folders

Code lives outside this folder, next to it: <work>/repos/<slug>, <work>/worktrees/<slug>/<ID>-<name>,
<work>/scratch/<slug>/<ID>. <work> is the folder that holds spiral/, or $SPIRAL_WORK if set.
"""
import datetime
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
CODE = re.compile(r"^[A-Z]{2,5}$")
OLD = "archive/process-v5"
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def local_tz():
    try:
        return ZoneInfo("Asia/Ho_Chi_Minh")
    except ZoneInfoNotFoundError:
        return datetime.timezone(datetime.timedelta(hours=7))


TZ = local_tz()
TODAY = datetime.datetime.now(TZ).date().isoformat()


def version():
    m = re.search(r"^## (\d+\.\d+\.\d+)", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else "unknown"


def stamp(text):
    return text.replace("- Process version (from CHANGELOG.md):", f"- Process version (from CHANGELOG.md): {version()}")


def fail(msg):
    print(msg)
    sys.exit(1)


def product(slug):
    p = ROOT / "products" / slug
    if not p.is_dir():
        fail(f"No product folder products/{slug}/. Run new-product first.")
    m = re.search(r"^- Code: (\S+)", (p / "overview.md").read_text(encoding="utf-8"), re.M)
    if not m:
        fail(f"products/{slug}/overview.md has no '- Code:' line.")
    return p, m.group(1)


def next_number(folder, pattern):
    nums = [int(m.group(1)) for f in folder.rglob("*") for m in [re.search(pattern, f.name)] if m]
    return max(nums, default=0) + 1


def short(name):
    if not SLUG.match(name):
        fail("Short name must be lowercase words joined by hyphens, for example refund-limit.")
    return name


def new_product(slug, code, owner):
    if not SLUG.match(slug):
        fail("Slug must be lowercase words joined by hyphens.")
    if not CODE.match(code):
        fail("Code must be 2 to 5 capital letters.")
    used = {m.group(1) for ov in list(ROOT.glob("products/*/overview.md")) + list(ROOT.glob("archive/**/overview.md")) for m in [re.search(r"^- Code: ([A-Z]{2,5})\s*$", ov.read_text(encoding="utf-8"), re.M)] if m}
    if code in used or (ROOT / "products" / slug).exists():
        fail("Slug or code already used. Codes are never reused, even after archiving.")
    dest = ROOT / "products" / slug
    shutil.copytree(ROOT / "templates" / "product", dest)
    ov = dest / "overview.md"
    ov.write_text(ov.read_text(encoding="utf-8").replace("<Product name>", slug).replace("- Code: (2 to 5 capital letters, see conventions.md)", f"- Code: {code}", 1).replace("- Slug:", f"- Slug: {slug}", 1).replace("- Owner:", f"- Owner: {owner}", 1), encoding="utf-8")
    board()
    print(f"Created products/{slug}/ with code {code}. Next: fill in overview.md, copy templates/repo/ into its code repo.")


def next_backlog_number(p, code):
    text = " ".join(f.name for f in p.rglob("*")) + (p / "backlog.md").read_text(encoding="utf-8")
    return max((int(x) for x in re.findall(rf"\b{code}-(\d+)", text)), default=0) + 1


def new_incident(slug, name):
    p, code = product(slug)
    d = p / "incidents"
    d.mkdir(exist_ok=True)
    n = max((int(x) for x in re.findall(rf"\b{code}-INC-(\d+)", " ".join(f.name for f in d.iterdir()))), default=0) + 1
    f = d / f"{TODAY}-{code}-INC-{n:03d}-{short(name)}.md"
    f.write_text(stamp((ROOT / "templates" / "incident.md").read_text(encoding="utf-8")).replace("<short title>", f"{code}-INC-{n:03d} {name}").replace("Declared at:", f"Declared at: {now():{WHEN}}", 1), encoding="utf-8")
    print(f"Created {f.relative_to(ROOT)}. First: stop the harm (process/incident.md).")


def new_nightly(slug, time="04:00"):
    p, code = product(slug)
    if not re.match(r"^\d{2}:\d{2}$", time):
        fail("Time must be HH:MM, for example 04:00.")
    f = p / "nightly" / "nightly-audit.md"
    if f.exists():
        fail(f"{f.relative_to(ROOT)} already exists.")
    f.write_text(stamp((ROOT / "templates" / "nightly-audit.md").read_text(encoding="utf-8")).replace("<product>", f"{slug} ({code})").replace("default 04:00, product time zone):", f"default 04:00, product time zone): {time}"), encoding="utf-8")
    print(f"Created {f.relative_to(ROOT)} at {time}. Tell the user the run time; they can name another.")


def scratch():
    here = Path.cwd()
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=here, capture_output=True, text=True)
    if top.returncode:
        fail("Run this inside the task's worktree.")
    top = Path(top.stdout.strip())
    branch = git("rev-parse", "--abbrev-ref", "HEAD", cwd=top)
    if branch in ("main", "master", "HEAD"):
        fail(f"{top} is on {branch}. Open the task's worktree, not the main checkout.")
    for sub in ("inputs", "scripts", "outputs"):
        (top / ".scratch" / sub).mkdir(parents=True, exist_ok=True)
    common = Path(git("rev-parse", "--git-common-dir", cwd=top))
    exclude = (common if common.is_absolute() else top / common) / "info" / "exclude"
    exclude.parent.mkdir(parents=True, exist_ok=True)
    lines = exclude.read_text(encoding="utf-8").splitlines() if exclude.exists() else []
    if "/.scratch/" not in lines:
        exclude.write_text("\n".join(lines + ["/.scratch/"]) + "\n", encoding="utf-8")
    print(f"Scratch ready: {top / '.scratch'} (inputs, scripts, outputs). Git ignores it; it goes when the worktree is deleted.")


OUTSIDE = {"spiral/", "inputs/", "scripts/", "outputs/", ".scratch/"}
LIVE = ("process", "rules", "templates", "AGENTS.md", "README.md", "conventions.md")


def check():
    bad = []
    for p in ROOT.rglob("*.md"):
        parts = p.relative_to(ROOT).parts
        if "archive" in parts or ".scratch" in parts:
            continue
        bases = [ROOT, p.parent, ROOT / "templates/repo", ROOT / "templates/product", ROOT / "rules"]
        if parts[0] not in LIVE:
            bases += [ROOT / OLD, ROOT / OLD / "templates/cycle"]
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for ref in re.findall(r"`([^`\s]+)`", line):
                if "<" in ref or ref in OUTSIDE or not re.search(r"(\.md|\.py|/)$", ref):
                    continue
                if not any((b / ref).exists() for b in bases):
                    bad.append(f"{p.relative_to(ROOT).as_posix()}:{n}: missing {ref}")
    for f in ROOT.glob("products/*/cycles/*/cycle.md"):
        t = f.read_text(encoding="utf-8")
        if stage_of(t) not in CYCLE_STAGES + ["stopped"]:
            bad.append(f"{f.relative_to(ROOT)}: '- Stage:' must be one of {', '.join(CYCLE_STAGES)} or stopped")
        bad += effort_log_errors(f, t)
    for f in ROOT.glob("products/*/items/*.md"):
        t = f.read_text(encoding="utf-8")
        if stage_of(t) not in ITEM_STAGES:
            bad.append(f"{f.relative_to(ROOT).as_posix()}: '- Stage:' must be one of {', '.join(ITEM_STAGES)}")
        bad += effort_log_errors(f, t)
    for f in ROOT.glob("products/*/deploys.md"):
        for d in deploy_rows(f.parent):
            if d["Result"] and not re.match(r"(ok|rolled back|not deployed)\b", d["Result"].lower()):
                bad.append(f"{f.relative_to(ROOT).as_posix()}: {d['Deploy']} Result must be ok, rolled back or not deployed, not '{d['Result']}'")
    for d in ROOT.glob("products/*/simple"):
        if [x for x in d.rglob("*") if x.is_file() and x.name != ".keep"]:
            bad.append(f"products/{d.parent.name}/simple/: simple lane items from 5.x, which 6.0.0 no longer reads: finish them on 5.2.0 or open a new item from each (new-item)")
    for f in ROOT.glob("products/*/fast-lane/*.md"):
        if stage_of(f.read_text(encoding="utf-8")) not in FAST_STAGES:
            bad.append(f"{f.relative_to(ROOT)}: '- Stage:' must be one of {', '.join(FAST_STAGES)}")
    bad += prototype_errors()
    for d in (ROOT / "products").iterdir() if (ROOT / "products").exists() else []:
        if d.is_dir() and not SLUG.match(d.name):
            bad.append(f"products/{d.name}: slug must be lowercase words joined by hyphens")
    print("\n".join(bad) or "File references and names: OK")
    lint = subprocess.run([sys.executable, "-I", str(ROOT / "templates/repo/tools/unslop_lint.py"), str(ROOT)], capture_output=True, text=True)
    print("Unslop lint:", lint.stdout.strip().splitlines()[-1])
    if bad or lint.returncode:
        if lint.returncode:
            print(lint.stdout)
        sys.exit(1)


def effort_log_errors(f, t):
    bad = []
    for r in table_rows(t, EFFORT_LOG):
        if len(r) >= 6 and r[4] and r[5]:
            want = EFFORT_UNITS.get(r[4].lower())
            if want is None or str(want) != r[5]:
                bad.append(f"{f.relative_to(ROOT)}: effort log row '{r[0]}' has effort '{r[4]}' and units '{r[5]}' (low 1, medium 2, high 3, xhigh 5, max 8)")
    return bad


TOOLS = {
    "python": [["python3"], ["python"]],
    "node": [["node"]],
    "npm": [["npm"]],
    "go": [["go"]],
    "rust": [["rustc"], ["cargo"]],
    "java": [["java"]],
    "git": [["git"]],
    "gh": [["gh"]],
    "docker": [["docker"]],
    "browser": [["chromium"], ["chromium-browser"], ["google-chrome"], ["google-chrome-stable"], ["chrome"],
                ["microsoft-edge"], ["microsoft-edge-stable"], ["brave-browser"], ["brave"]],
    "playwright": [["playwright"]],
    "gcloud": [["gcloud"]],
    "gsutil": [["gsutil"]],
    "bq": [["bq"]],
    "s3": [["aws"], ["s3cmd"], ["s5cmd"]],
    "wrangler": [["wrangler"]],
    "cloudflared": [["cloudflared"]],
    "claude": [["claude"]],
    "codex": [["codex"]],
}

TASKS = {
    "workspace": ["python"],
    "repo-work": ["git", "gh"],
    "typescript": ["node", "npm"],
    "python": ["python"],
    "go": ["go"],
    "rust": ["rust"],
    "java": ["java"],
    "containers": ["docker"],
    "ui-verify": ["browser", "playwright"],
    "research": ["claude"],
    "fact-check": ["codex"],
    "code-mode": ["python"],
    "gcp": ["gcloud", "gsutil", "bq"],
    "s3": ["s3"],
    "cloudflare": ["wrangler"],
    "cloudflare-tunnel": ["cloudflared"],
}


def playwright_present():
    if shutil.which("playwright"):
        return True
    try:
        import importlib.util
        return importlib.util.find_spec("playwright") is not None
    except Exception:
        return False


def browser_dirs():
    import os
    dirs = [os.environ.get("PLAYWRIGHT_BROWSERS_PATH", ""), str(Path.home() / ".cache" / "ms-playwright"),
            "/ms-playwright", "/opt/pw-browsers"]
    return [Path(d) for d in dirs if d and Path(d).is_dir()]


BROWSER_APPS = [
    "/Applications/Google Chrome.app", "/Applications/Chromium.app", "/Applications/Microsoft Edge.app",
    "/Applications/Brave Browser.app", "/Applications/Google Chrome for Testing.app",
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
]


def browser_present():
    """Any Chromium-based browser counts: Chromium, Chrome, Chrome for Testing, Edge, Brave."""
    if any(shutil.which(c[0]) for c in TOOLS["browser"]):
        return True
    if any(Path(a).exists() for a in BROWSER_APPS):
        return True
    return any(x.name.startswith(("chromium", "chrome")) for d in browser_dirs() for x in d.iterdir())


def present(name):
    if name == "playwright":
        return playwright_present()
    if name == "browser":
        return browser_present()
    return any(shutil.which(c[0]) for c in TOOLS[name])


def tools(task=None):
    if task and task not in TASKS:
        fail("Unknown task. Known tasks: " + ", ".join(TASKS))
    found = {t: present(t) for t in TOOLS}
    if task:
        missing = [t for t in TASKS[task] if not found[t]]
        print(f"{task}: " + ("ready" if not missing else "missing " + ", ".join(missing)))
        sys.exit(1 if missing else 0)
    print("Tools:")
    for t, ok in found.items():
        print(f"  {'yes' if ok else 'no ':3}  {t}")
    print("Tasks:")
    for t, need in TASKS.items():
        missing = [n for n in need if not found[n]]
        print(f"  {'ready  ' if not missing else 'blocked'}  {t}" + ("" if not missing else "  (missing " + ", ".join(missing) + ")"))


def work_root():
    import os
    return Path(os.environ.get("SPIRAL_WORK") or ROOT.parent)


def git(*args, cwd=None):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        fail(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout.strip()


def repo_info(p):
    ov = (p / "overview.md").read_text(encoding="utf-8")
    url = re.search(r"^- Repo URL: (\S+)", ov, re.M)
    branch = re.search(r"^- Default branch: (\S+)", ov, re.M)
    if not url:
        fail(f"{p.relative_to(ROOT)}/overview.md has no '- Repo URL:' value.")
    return url.group(1), branch.group(1) if branch else "main"


def checkout(slug, item_id, name, kind=None):
    p, code = product(slug)
    if not re.match(rf"^{code}-(IN-|INC-|P-|C)?\d+$", item_id):
        fail(f"ID must belong to this product, for example {code}-118 or {code}-C017.")
    kind = kind or ("spike" if f"{code}-P-" in item_id else "feat")
    if f"{code}-P-" in item_id and kind != "spike":
        fail("A prototype gets a preview branch spike/<ID>-<short-name>, never merged (process/0-prototype.md).")
    if kind not in ("feat", "fix", "chore", "docs", "test", "refactor", "spike"):
        fail("Kind must be feat, fix, chore, docs, test, refactor or spike.")
    short(name)
    url, base = repo_info(p)
    w = work_root()
    main = w / "repos" / slug
    if not main.exists():
        main.parent.mkdir(parents=True, exist_ok=True)
        git("clone", url, str(main))
    git("fetch", "origin", cwd=main)
    tree = w / "worktrees" / slug / f"{item_id}-{name}"
    branch = f"{kind}/{item_id}-{name}"
    if tree.exists():
        print(f"Worktree already exists: {tree}")
    else:
        tree.parent.mkdir(parents=True, exist_ok=True)
        git("worktree", "add", "-b", branch, str(tree), f"origin/{base}", cwd=main)
    scratch = w / "scratch" / slug / item_id
    for d in ("inputs", "scripts", "outputs"):
        (scratch / d).mkdir(parents=True, exist_ok=True)
    print(f"Code:    {tree} (branch {branch}, from origin/{base})")
    print(f"Scratch: {scratch} (inputs/ untrusted, scripts/ yours, outputs/ drafts; never committed)")


def cleanup(flag=None):
    import time
    apply = flag == "--apply"
    if flag not in (None, "--apply"):
        fail("Usage: cleanup [--apply]")
    w = work_root()
    found = False
    for main in sorted((w / "repos").glob("*")) if (w / "repos").exists() else []:
        slug = main.name
        p = ROOT / "products" / slug
        base = repo_info(p)[1] if p.exists() else "main"
        subprocess.run(["git", "fetch", "origin"], cwd=main, capture_output=True)
        listing = git("worktree", "list", "--porcelain", cwd=main)
        for chunk in listing.split("\n\n"):
            path = re.search(r"^worktree (.+)$", chunk, re.M)
            br = re.search(r"^branch refs/heads/(.+)$", chunk, re.M)
            if not path or not br or Path(path.group(1)).resolve() == main.resolve():
                continue
            b = br.group(1)
            merged = subprocess.run(["git", "merge-base", "--is-ancestor", b, f"origin/{base}"], cwd=main).returncode == 0
            start = subprocess.run(["git", "reflog", "show", "--format=%H", b], cwd=main, capture_output=True, text=True).stdout.split()
            has_work = bool(start) and start[-1] != git("rev-parse", b, cwd=main)
            dirty = bool(git("status", "--porcelain", cwd=path.group(1)))
            if dirty:
                print(f"skipped, uncommitted changes: {path.group(1)}")
                continue
            if not (merged and has_work):
                continue
            found = True
            item = Path(path.group(1)).name.split("-")
            item_id = "-".join(item[:3]) if len(item) > 2 and item[1] in ("IN", "P") else "-".join(item[:2])
            scratch = w / "scratch" / slug / item_id
            print(f"merged: {path.group(1)} (branch {br.group(1)}), scratch {scratch if scratch.exists() else 'none'}")
            if apply:
                git("worktree", "remove", path.group(1), cwd=main)
                git("branch", "-d", br.group(1), cwd=main)
                if scratch.exists():
                    shutil.rmtree(scratch)
    cutoff = time.time() - 14 * 86400
    for d in sorted((w / "scratch").glob("*/*")) if (w / "scratch").exists() else []:
        newest = max([f.stat().st_mtime for f in d.rglob("*")] + [d.stat().st_mtime])
        if newest < cutoff:
            found = True
            print(f"stale (no change in 14 days, kept): {d}")
    if not found:
        print("Nothing to clean up.")
    elif not apply:
        print("Dry run. Move anything worth keeping out of scratch/outputs, then run: cleanup --apply")


CYCLE_STAGES = ["plan", "risk", "build", "verify", "gate", "release", "review", "done"]
CYCLE_STEPS = {"plan": "4-plan.md", "risk": "5-risk-prototype.md", "build": "6-build.md", "verify": "7-verify.md",
               "gate": "8-eval-gate.md", "release": "9-release-watch.md", "review": "10-review.md"}
FAST_STAGES = ["build", "review", "done"]
FAST_TYPES = {
    "bug fix": (["Failing test added (link)"], ["Test passes", "Bug no longer reproduces"], ["One person reviewed the change"]),
    "clarify requirement": (["Decision and why"], [], ["Logged in decision-log.md"]),
    "small task": ([], ["Unit test written first and failing", "Existing unit and integration tests still pass",
                        "Comment review run on the diff"], ["Person approved", "Unslop lint passes"]),
    "wording": (["Draft (by agent)"], [], ["Person approved", "Unslop lint passes"]),
}
PROOF_KINDS = {"screenshot": ".png", "output": ".log"}
PNG = b"\x89PNG\r\n\x1a\n"
EFFORT_UNITS = {"low": 1, "medium": 2, "high": 3, "xhigh": 5, "extra high": 5, "max": 8}
EFFORT_LOG = "## Effort log"


def field(text, label):
    m = re.search(rf"^- {re.escape(label)}[^:\n]*:(.*)$", text, re.M)
    if not m:
        return ""
    v = re.split(r"\s{2,}[A-Z][\w ()]*:", m.group(1))[0].strip()
    if re.fullmatch(r"[A-Z][\w ()]*:.*", v):
        return ""
    return "" if " / " in v or v.startswith("(") else v


def first_word(v):
    return v.split()[0].strip(",.;").lower() if v.split() else ""


def ticked(text, label):
    return bool(re.search(rf"^- \[[xX]\] {re.escape(label)}", text, re.M))


def raw(text, label):
    """The whole value after a label, slashes and all (field() treats ' / ' as an unfilled choice)."""
    m = re.search(rf"^- {re.escape(label)}[^:\n]*:[ \t]*(.*)$", text, re.M)
    return m.group(1).strip() if m else ""


def setv(text, label, value):
    return re.sub(rf"^(- {re.escape(label)}[^:\n]*:).*$", lambda m: f"{m.group(1)} {value}".rstrip(), text, count=1, flags=re.M)


def vendor(value):
    return first_word(value) if first_word(value) in ("claude", "codex") else ""


def yes_no(text, label):
    v = raw(text, label)
    if {"yes", "no"} <= set(re.findall(r"[a-z]+", v.lower())):
        return ""
    return first_word(v) if first_word(v) in ("yes", "no") else ""


def over_budget_yes(text):
    m = re.search(r"Over budget\?[^:\n]*:[ \t]*(.*)$", text, re.M)
    return bool(m) and "yes" in m.group(1).lower()


def stage_of(text):
    m = re.search(r"^- Stage: (\w+)", text, re.M)
    return m.group(1) if m else ""


def set_stage(path, new):
    path.write_text(re.sub(r"^- Stage: \w+", f"- Stage: {new}", path.read_text(encoding="utf-8"), count=1, flags=re.M), encoding="utf-8")


def table_rows(text, heading, one=False):
    """Rows up to the next heading; with one, up to the end of the first table, for files with several tables in a section."""
    part = text.split(heading, 1)
    if len(part) < 2:
        return []
    rows, started = [], heading.startswith("|")
    lines = part[1].splitlines()[1:]
    for n, line in enumerate(lines):
        if line.startswith("#"):
            break
        if line.startswith("|"):
            if one and started and n + 1 < len(lines) and lines[n + 1].startswith("|-"):
                break
            started = True
            if not line.startswith("|-"):
                rows.append([c.strip() for c in line.strip().strip("|").split("|")])
        elif started and one and line.strip():
            break
    # A heading such as "### Effort log" sits above the table, so the header row is in rows.
    # A heading such as "| ID | Level" is the start of the header row itself, so it is not.
    return rows if heading.startswith("|") else rows[1:]


def put_rows(text, header, rows):
    """Replace the data rows of the table whose header line starts with header."""
    lines = text.split("\n")
    i = next(n for n, line in enumerate(lines) if line.startswith(header))
    j = i + 2
    while j < len(lines) and lines[j].startswith("|"):
        j += 1
    lines[i + 2:j] = ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(lines)


def effort_total(text):
    return sum(int(r[-1]) for r in table_rows(text, EFFORT_LOG) if r and r[-1].isdigit())


def number(text):
    m = re.search(r"\d+", text or "")
    return int(m.group()) if m else 0


def cycle_budget(cycle_text, default):
    """The cycle's own "Effort budget for this cycle" when the line starts with a number, else the product default."""
    m = re.match(r"\s*(\d+)", field(cycle_text, "Effort budget for this cycle"))
    return int(m.group(1)) if m else default


def items(p):
    """Every tracked item of a product: (kind, id, path, stage-or-status)."""
    out, named = [], set()
    for f in sorted((p / "items").glob("*.md")) if (p / "items").exists() else []:
        t = f.read_text(encoding="utf-8")
        named |= set(re.findall(r"[A-Z]+-IN-\d+", raw(t, "From")))
        out.append(("item", re.search(r"[A-Z]+-\d+", f.name).group(), f, stage_of(t)))
    for d in sorted((p / "cycles").glob("*-C[0-9]*")) if (p / "cycles").exists() else []:
        if d.is_dir() and (d / "cycle.md").exists():
            out.append(("cycle", re.search(r"[A-Z]+-C\d+", d.name).group(), d, stage_of((d / "cycle.md").read_text(encoding="utf-8"))))
    for f in sorted((p / "fast-lane").glob("*.md")) if (p / "fast-lane").exists() else []:
        out.append(("fast lane", re.search(r"[A-Z]+-\d+", f.name).group(), f, stage_of(f.read_text(encoding="utf-8"))))
    for f in sorted((p / "prototypes").glob("*.md")) if (p / "prototypes").exists() else []:
        out.append(("prototype", re.search(r"[A-Z]+-P-\d+", f.name).group(), f, stage_of(f.read_text(encoding="utf-8"))))
    for f in sorted((p / "incidents").glob("*.md")) if (p / "incidents").exists() else []:
        out.append(("incident", re.search(r"[A-Z]+-INC-\d+", f.name).group(), f, field(f.read_text(encoding="utf-8"), "Status") or "open"))
    for f in sorted((p / "intake").glob("*.md")) if (p / "intake").exists() else []:
        t, iid = f.read_text(encoding="utf-8"), re.search(r"[A-Z]+-IN-\d+", f.name).group()
        state = "routed" if ticked(t, "Owner confirmed the route") else "moved" if iid in named else "open"
        out.append(("intake", iid, f, state))
    return out


def find_item(slug, item_id):
    p, code = product(slug)
    for kind, i, path, state in items(p):
        if i == item_id:
            return p, kind, path
    fail(f"No item {item_id} in products/{slug}/.")


def owner_of(p):
    return field((p / "overview.md").read_text(encoding="utf-8"), "Owner")


# 5.x cycles and fast lane items finish on the 5.2.0 rules (archive/process-v5). Nothing creates new ones.

def cycle_gate(d, current):
    c = (d / "cycle.md").read_text(encoding="utf-8")
    tp = (d / "test-plan.md").read_text(encoding="utf-8") if (d / "test-plan.md").exists() else ""
    if current == "plan":
        return [] if ticked(tp, "Reviewed and approved") else ["test-plan.md: a person ticks 'Reviewed and approved' before any code"]
    if current == "risk":
        return [] if field(c, "Review decision") else ["cycle.md 2b: the prototype review decision (go ahead / change the plan / drop) is empty"]
    if current == "build":
        rows = [r for r in table_rows(tp, "| ID | Level") if any(r)]
        if not rows:
            return ["test-plan.md: no test cases listed"]
        red = [r[0] for r in rows if re.match(r"red\b", r[-1].lower())]
        other = [f"{r[0]} ({r[-1] or 'empty'})" for r in rows if not re.match(r"(green|red)\b", r[-1].lower())]
        bad = [f"test-plan.md: still red: {', '.join(red)}"] if red else []
        return bad + ([f"test-plan.md: status is not green: {', '.join(other)}"] if other else [])
    if current == "verify":
        cr = (d / "comment-review.md").read_text(encoding="utf-8") if (d / "comment-review.md").exists() else ""
        need = ["All MUST KILL flags fixed", "No comments left outside"]
        return [f"comment-review.md: tick '{n}'" for n in need if not ticked(cr, n)]
    if current == "gate":
        er = (d / "eval-report.md").read_text(encoding="utf-8")
        res, who = field(er, "Result"), field(er, "Signed off by")
        bad = []
        if not res.startswith("pass"):
            bad.append(f"eval-report.md: Result is '{res or 'empty'}', needs pass or pass with conditions")
        if not who:
            bad.append("eval-report.md: a person signs 'Signed off by'")
        return bad
    if current == "release":
        rel = d / "release.md"
        if not rel.exists():
            return []
        rt = rel.read_text(encoding="utf-8")
        outcome = field(rt, "Released to everyone")
        bad = [] if outcome else ["release.md: Outcome (released to everyone, or rolled back with incident ID) is empty"]
        if first_word(raw(rt, "Rollback tried")) in ("", "no", "not", "none", "n/a"):
            bad.append("release.md: 'Rollback tried outside production' needs the date and result of the rollback tried once")
        if not raw(rt, "Flag or rollout method"):
            bad.append("release.md: 'Flag or rollout method' is empty (write none if the release has no flag)")
        rows = table_rows(rt, "| Stage | Date")
        if first_word(outcome).startswith("roll"):
            rows = [r for r in rows if len(r) > 2 and r[1]]
        if not rows:
            bad.append("release.md: fill the date and who said go on the last stage the release reached")
        elif len(rows[-1]) < 3 or not rows[-1][2]:
            bad.append(f"release.md: name who said go on the final stage row ({rows[-1][0]})")
        return bad
    if current == "review":
        bad = []
        if first_word(field(c, "Gate decision")) not in ("go", "change", "stop"):
            bad.append("cycle.md: Gate decision must be go, change or stop")
        if not field(c, "Objectives for the next cycle"):
            bad.append("cycle.md: Objectives for the next cycle are empty")
        return bad
    return ["already done"]


def fast_type(t):
    v = raw(t, "Type").lower()
    return "" if " / " in v else next((k for k in FAST_TYPES if v.startswith(k)), "")


def fast_gate(f, current):
    t = f.read_text(encoding="utf-8")
    if current not in ("build", "review"):
        return ["already done"]
    kind = fast_type(t)
    if not kind:
        return ["Type: write one of bug fix, clarify requirement, small task or wording"]
    fields, build_ticks, review_ticks = FAST_TYPES[kind]
    bad = [] if ticked(t, "Estimate is 3 points or less") else ["tick 'Estimate is 3 points or less' (otherwise it belongs in a cycle)"]
    bad += [f"{kind}: fill '{x}'" for x in fields if not raw(t, x)]
    bad += [f"{kind}: tick '{x}'" for x in build_ticks if not ticked(t, x)]
    if current == "review":
        bad += [f"{kind}: a person ticks '{x}'" for x in review_ticks if not ticked(t, x)]
    return bad


# Items (process/1-item.md): design, build, ship, done, or stopped. The checks for leaving each stage live here.

ITEM_STAGES = ["design", "build", "ship", "done", "stopped"]
POINTS = [1, 2, 3, 5, 8, 13]
SMALL, BIG = 3, 8
QUESTIONS, CHALLENGE, CRITERIA, VALUES = "| Owner question", "| Challenge round", "| ID | Criterion", "| Value | Where"
STAGED = "| Deploy | Value"
STAGED_TABLE = ("| Deploy | Value | Seen there | As expected there (can-deploy copies them here when the next stage passes) |\n"
                "|--------|-------|------------|-------------------------------------------------------------------------|\n")
SLICES, RUNS, CHANGED, REVIEWERS, FINDINGS = "| Slice |", "| Date | Commit | Criterion", "| Test file", "| Reviewer (agent", "| ID | Hit"
DIFFS, DEPLOYS = "| Difference |", "| Deploy | Stage"
NOT_DONE = ("", "no", "not", "none", "n/a", "pending", "tbd", "todo", "unknown", "waiting", "later", "?")
SECRETS = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("API key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("Google key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}")),
    ("assigned secret", re.compile(r"(?i)\b(password|passwd|secret|api[_-]?key|access[_-]?key|token)\b\s*[:=]\s*['\"][^'\"\s]{8,}['\"]")),
]
ROLLBACK_BAD = re.compile(r"\b(fail\w*|did not|didn't|not work\w*|broke\w*)\b", re.I)
DATA_LOST = re.compile(r"\b(fail\w*|did not|didn't|(data|rows?|fields?) ((was|were|is|are|got) )?lost|lost (data|rows?|fields?))\b", re.I)
GIVEN_BAD = re.compile(r"\b(builder\W?s?|notes?|none|nothing)\b", re.I)
TRIED_BAD = re.compile(r"\b(not run|not tried|none|nothing|skipped|did not|didn't|fail\w*)\b", re.I)
EVAL_BAD = re.compile(r"\b(fail\w*|not|didn't)\b", re.I)
COMMIT = re.compile(r"[0-9a-f]{7,40}")
TEST_FILE = re.compile(r"(^|/)(tests?|__tests__|specs?)/|(^|/)test_[^/]+$|_test\.\w+$|\.(test|spec)\.\w+$")
QUOTED = re.compile("[\"\u201c\u201d][^\"\u201c\u201d]+[\"\u201c\u201d]")
DATE = re.compile(r"\b(\d{4}-\d\d-\d\d)(?:[ T](\d\d:\d\d))?")
STAMP = re.compile(r"\b\d{4}-\d\d-\d\d \d\d:\d\d\b")
CALLS = (("fix more", r"\bfix more\b"), ("cut", r"\bcut the scope\b"), ("accept", r"\baccept"), ("stop", r"\bstop\b"))
NEGATION = re.compile(r"not|no|don't|dont|never|except|without|but|reject\w*|refuse\w*|won't|can't|cannot")
OPEN_ANSWER = ("", "pending", "tbd", "todo", "unknown", "waiting", "later", "?")
ROLES = ("bridge", "scout", "maker", "attacker", "devops")


def item_name(f):
    return re.match(r"\d{4}-\d\d-\d\d-[A-Z]+-\d+-(.+)\.md$", f.name).group(1)


def item_tree(slug, f, item_id):
    return work_root() / "worktrees" / slug / f"{item_id}-{item_name(f)}"


def new_item(slug, name, points=None, undo=None):
    p, code = product(slug)
    short(name)
    if undo not in (None, "can-undo"):
        fail("The last word is can-undo, and only when the item can be undone (no money, personal data, security settings or data migration). Leave it out otherwise.")
    if points is not None and number(points) >= 21:
        fail("21 points is too big to see clearly: split it into items of 13 points or less first (process/1-item.md).")
    if points is not None and (not points.isdigit() or int(points) not in POINTS):
        fail("Points must be 1, 2, 3, 5, 8 or 13. Leave them out when design will set them.")
    f, iid = make_item(p, code, name, {**({"Points": points} if points else {}), **({"Can be undone": "yes"} if undo else {})})
    print(f"Created {f.relative_to(ROOT).as_posix()} at {stage_of(f.read_text(encoding='utf-8'))}. Next: process/1-item.md.")


def make_item(p, code, name, lines):
    iid = f"{code}-{next_backlog_number(p, code):03d}"
    (p / "items").mkdir(exist_ok=True)
    f = p / "items" / f"{TODAY}-{iid}-{short(name)}.md"
    s = stamp((ROOT / "templates" / "item.md").read_text(encoding="utf-8")).replace("<short title>", f"{iid} {name}")
    for label, value in {"Date": TODAY, "Owner": owner_of(p), **lines}.items():
        s = setv(s, label, value)
    if 0 < number(lines.get("Points")) <= SMALL and lines.get("Can be undone") == "yes":
        s = re.sub(r"^- Stage: \w+", "- Stage: build", s, count=1, flags=re.M)
    f.write_text(s, encoding="utf-8")
    return f, iid


def item_rows(t, header):
    return table_rows(t, header, one=True)


def has_table(t, header):
    return any(line.startswith(header) for line in t.split("\n"))


def criteria(t):
    return [(r + [""] * 6)[:6] for r in item_rows(t, CRITERIA)]


def proved_commit(t):
    """The one commit every criterion passed on, or ''."""
    rows = criteria(t)
    commits = {r[5] for r in rows}
    return commits.pop() if rows and len(commits) == 1 and all(r[4].lower() == "pass" for r in rows) else ""


def same(a, b):
    return bool(a and b and len(a) >= 7 and len(b) >= 7 and (a.startswith(b) or b.startswith(a)))


def owners_words(p, v):
    """An approval or a switch counts only as the owner's words in quotes, with the owner's name outside the quotes and a date."""
    owner, v = owner_of(p).strip().lower(), v or ""
    rest = QUOTED.sub(" ", v).lower()
    at = when(v, start=True)
    return bool(owner and QUOTED.search(v) and at and at <= now() and re.search(rf"(?<!\w){re.escape(owner)}(?!\w)", rest))


def when(v, start=False):
    """The first date in v with its time; a date alone counts as the end of that day, or its start for when a switch was turned off."""
    m = DATE.search(v or "")
    if not m:
        return None
    try:
        if m.group(2):
            return datetime.datetime.strptime(f"{m.group(1)} {m.group(2)}", WHEN)
        day = datetime.datetime.strptime(m.group(1), "%Y-%m-%d")
    except ValueError:
        return None
    return day if start else day.replace(hour=23, minute=59)


def switch(p, label):
    """A product's approval switch: (when it was turned off, '') or (None, why it asks). Empty, unclear or unsigned means ask."""
    lines = re.findall(rf"^- {re.escape(label)}\b[^:\n]*:[ \t]*(.*)$", (p / "overview.md").read_text(encoding="utf-8"), re.M)
    if len(lines) > 1:
        return None, f"{label} is ask: the overview has more than one '{label}' line, which is unclear"
    v = lines[0].strip() if lines else ""
    if not re.match(r"off\b", v.lower()):
        return None, f"{label} is ask"
    rest = DATE.sub(" ", QUOTED.sub(" ", v)).lower()[3:].replace(owner_of(p).strip().lower() or "\0", " ")
    if re.search(r"\bask", rest):
        return None, f"{label} is ask: the line says off and ask, which is unclear"
    if re.search(r"[a-z]", rest):
        return None, f"{label} is ask: the line says more than off, the owner's words in quotes, their name and when, which is unclear"
    if not owners_words(p, v):
        return None, f"{label} is ask: off counts only with the owner's words in quotes, their name and a real date"
    return when(v, start=True), ""


def plan_gaps(p, t):
    """The plan approval: the owner's words, or off when the product's plan approval is off and the item can be undone."""
    v = raw(t, "Plan approved")
    if re.match(r"off\b", v.lower()):
        off, why = switch(p, "Plan approval")
        if off is None:
            return [f"Plan approved is off, but {why}: the owner approves the plan, in their words in quotes, with their name and when"]
        if yes_no(t, "Can be undone") != "yes":
            return ["Plan approved is off, but it can't be undone, so the owner approves its plan (process/1-item.md, Approval switches)"]
        return []
    if not owners_words(p, v):
        return ["Plan approved: the owner's words in quotes, their name and when; or off, when the product's plan approval is off and it can be undone"]
    return []


def beyond_gaps(p, t):
    v = raw(t, "Beyond the plan")
    if not v or re.match(r"none\b", v.lower()) or owners_words(p, v):
        return []
    return [f"Beyond the plan: '{v[:60]}' is work the approved plan doesn't cover; the owner's words in quotes, their name and when, or take it out"]


def two_builds(t):
    return yes_no(t, "Can be undone") == "no" or yes_no(t, "Right answer unclear") == "yes"


def second_build(t):
    """The Second build line: (vendor, branch, commit)."""
    v = raw(t, "Second build")
    words = [w.strip(",;.") for w in v.split()]
    commits = [w for w in words if COMMIT.fullmatch(w)]
    return vendor(v), next((w for w in words if "/" in w), ""), commits[-1] if commits else ""


def safe_at(t):
    return safe_in(raw(t, "Safety check"))


def safe_in(v):
    """The commit DevOps said safe at, or '': not safe, empty, no commit, or not rollback, backup, order and timing, then '; who, when'."""
    m = re.match(r"safe\b.*?\bat ([0-9a-f]{7,40})\b(.*);([^;]*)$", v.lower())
    if not m or not all(re.search(rf"\b{w}\b", m.group(2)) for w in ("rollback", "backup", "order", "timing")) \
            or not when(m.group(3)) or not re.search(r"[a-z]{2,}", DATE.sub(" ", m.group(3))):
        return ""
    return m.group(1)


def not_safe(t):
    return bool(re.match(r"not safe\b", raw(t, "Safety check").lower()))


def hits(t):
    return [(r + [""] * 7)[:7] for r in item_rows(t, FINDINGS) if r and r[0]]


def serious(r):
    """Only the attacker sets it; empty counts as serious."""
    return first_word(r[3]) != "no"


def owner_call(p, t, ids):
    """The owner's call after round 2: (latest call, accepted hit IDs, rounds of fix more). Nothing counts without the owner's words."""
    v = raw(t, "Owner's call after round 2")
    if not owners_words(p, v):
        return "", set(), 0
    out, said = QUOTED.sub(" ", v).lower(), " ".join(QUOTED.findall(v)).lower()

    def latest(text):
        found = [(m.start(), k) for k, pat in CALLS for m in re.finditer(pat, text)]
        return max(found)[1] if found else ""
    kind = latest(out) or latest(v.lower())
    (a, no), (b, no2) = accepts(out, ids), accepts(said, ids)
    more = max(len(re.findall(CALLS[0][1], out)), len(re.findall(CALLS[0][1], said)), 1 if kind == "fix more" else 0)
    return kind, (a | b) - no - no2, more


def accepts(text, ids):
    """Hit IDs the text accepts and refuses: an ID counts after accept, and never after a no, not, never or except."""
    words, low = re.findall(r"[a-z0-9'-]+|[;.:]", text), {i.lower(): i for i in ids}
    yes, no, state = set(), set(), ""
    for n, w in enumerate(words):
        if w.startswith("accept"):
            state = "no" if [x for x in words[max(0, n - 3):n] if re.fullmatch(r"not|no|don't|dont|never|won't|can't|cannot", x)] else "yes"
        elif w in (";", ".", ":", "fix", "cut", "stop", "more"):
            state = ""
        elif NEGATION.fullmatch(w):
            state = "no"
        elif w in low and state:
            (yes if state == "yes" else no).add(low[w])
    return yes, no


def round_state(p, t):
    """(round, rounds allowed, open serious hit IDs, the owner's call, accepted serious hit IDs)."""
    rows, rnd = hits(t), number(raw(t, "Round"))
    kind, accepted, more = owner_call(p, t, [r[0] for r in rows])
    accepted = accepted & {r[0] for r in rows if serious(r)} if rnd >= 2 else set()
    open_ = [r[0] for r in rows if serious(r) and not r[6] and r[0] not in accepted]
    return rnd, 2 + more, open_, kind, accepted


def owner_decides(p, t):
    """Why the owner decides on the attack now, or '': past the rounds allowed, or a serious hit open after the last of them."""
    rnd, allowed, open_, kind, accepted = round_state(p, t)
    if kind in ("stop", "cut"):
        return ""
    if rnd > allowed:
        return f"the review went past {allowed} rounds ({rnd})"
    if rnd >= 2 and rnd == allowed and open_:
        return f"a serious hit is open after round {rnd}"
    return ""


def serious_log(f, iid, rows):
    """Hits that were ever serious, each with the commit it was found on: {ID: Found on}. The attacker sets both; nobody lowers, removes or
    redates them afterwards. Send-back to design starts over."""
    log = f.parent / f"{iid}-proof" / "serious.log"
    was = dict((line.split() + [""])[:2] for line in log.read_text(encoding="utf-8").splitlines() if line.strip()) if log.is_file() else {}
    new = {r[0]: r[5] for r in rows if serious(r) and (r[0] not in was or (not was[r[0]] and r[5]))}
    if new:
        log.parent.mkdir(exist_ok=True)
        log.write_text("".join(f"{i} {c}".rstrip() + "\n" for i, c in sorted({**was, **new}.items())), encoding="utf-8")
    return was


def round_log(f, iid, t):
    """Each round and the commit it reviewed, as scripts saw them: a new commit reviewed is a new round, and the round never goes down."""
    log = f.parent / f"{iid}-proof" / "rounds.log"
    seen = dict(re.findall(r"^round (\d+) at (\S+)$", log.read_text(encoding="utf-8"), re.M)) if log.is_file() else {}
    rnd, rc = number(raw(t, "Round")), raw(t, "Commit reviewed")
    top = max((int(n) for n in seen), default=0)
    if rnd and rnd < top:
        return [f"Round {rnd}: round {top} reviewed {seen[str(top)]} already, and the round never goes down"]
    if rnd and str(rnd) in seen and not same(seen[str(rnd)], rc):
        return [f"Round {rnd}: round {rnd} reviewed {seen[str(rnd)]}; a new commit reviewed ({rc or 'empty'}) is round {top + 1}, "
                "and past round 2 only after the owner's call"]
    if rnd and COMMIT.fullmatch(rc) and str(rnd) not in seen:
        log.parent.mkdir(exist_ok=True)
        with log.open("a", encoding="utf-8") as out:
            out.write(f"round {rnd} at {rc}\n")
    return []


def fresh_attack(f, iid, design=False):
    """A step back clears the attack, so its rounds start again; back at design the serious hits go too."""
    for name in ("rounds.log",) + (("serious.log",) if design else ()):
        (f.parent / f"{iid}-proof" / name).unlink(missing_ok=True)


def open_questions(t):
    return [r[0] for r in item_rows(t, QUESTIONS) if r and r[0] and (len(r) < 2 or first_word(r[1]) in OPEN_ANSWER)]


def always_ask(p, t):
    """What needs the owner's go for an item even when release approval is off."""
    why = []
    if yes_no(t, "Can be undone") != "yes":
        why.append("it can't be undone")
    if open_questions(t):
        why.append("an owner question is open")
    v = raw(t, "Beyond the plan")
    if v and not re.match(r"none\b", v.lower()):
        why.append("the work goes beyond the plan")
    rnd, allowed, open_, kind, accepted = round_state(p, t)
    if accepted:
        why.append("a serious hit was accepted after round 2")
    elif open_:
        why.append("a serious hit is open" + (" after round 2" if rnd >= 2 else ""))
    limit = number(field((p / "overview.md").read_text(encoding="utf-8"), "Effort budget per item"))
    if limit and effort_total(t) > limit:
        why.append("the effort budget is over")
    return why


def design_gaps(p, t):
    """What design must hold before build; build checks it again, so an item that started at build meets it too."""
    bad, pts, undo = [], number(raw(t, "Points")), yes_no(t, "Can be undone")
    if pts >= 21:
        bad.append(f"Points is {pts}: split it into items of 13 points or less first")
    elif pts not in POINTS:
        bad.append("Points: 1, 2, 3, 5, 8 or 13")
    for label in ("Can be undone", "Right answer unclear", "Schema changes", "Output comes from a model"):
        if not yes_no(t, label):
            bad.append(f"{label}: yes or no")
    if not raw(t, "Check-ins").lower().startswith(("at the end", "along the way")):
        bad.append("Check-ins: at the end, or along the way when the requester asks")
    if not raw(t, "Request"):
        bad.append("Request: the request, copied word for word")
    if not raw(t, "Sharpened request"):
        bad.append("Sharpened request and plan: what will be built and how, the request made deeper, not bigger (rules/sharpen.md)")
    if not raw(t, "Studied first"):
        bad.append("Studied first: the real code path, data or screen looked at before the criteria")
    if not raw(t, "Reference to compare with"):
        bad.append("Reference to compare with: a real thing to compare the result with (at 3 points or less, the current behaviour)")
    bug = raw(t, "Bug fix test")
    if first_word(bug) in NOT_DONE and first_word(bug) != "none":
        bad.append("Bug fix test: the command that runs a bug fix's new test, or none")
    bad += [f"open owner question: {q}" for q in open_questions(t)]
    rows = criteria(t)
    if not rows:
        bad.append("acceptance criteria: at least one, as Given / When / Then with a proof kind")
    ids = [r[0] for r in rows]
    for r in rows:
        if not re.fullmatch(r"[A-Za-z0-9]+", r[0]) or ids.count(r[0]) > 1:
            bad.append(f"{r[0] or '(empty)'}: each criterion needs its own ID of letters and digits")
        if not {"given", "when", "then"} <= set(re.findall(r"[a-z]+", r[1].lower())):
            bad.append(f"{r[0]}: Given / When / Then: the criterion needs all three")
        if r[2].lower() not in PROOF_KINDS:
            bad.append(f"{r[0]}: proof kind must be screenshot or output, not '{r[2]}'")
    values = [(r + [""] * 5)[:5] for r in item_rows(t, VALUES) if r and r[0]]
    if not values:
        bad.append("expected real values: at least one value, where it is read and what is expected after deploy")
    bad += [f"expected real value {r[0]}: where it is read and what is expected" for r in values if not (r[1] and r[2])]
    if pts >= BIG or undo == "no":
        dv = vendor(raw(t, "Designed by"))
        other = [(r + [""] * 4)[:4] for r in item_rows(t, CHALLENGE) if len(r) > 2 and vendor(r[1]) and vendor(r[1]) != dv and r[2]]
        rounds = sorted({r[0] for r in other})
        if not dv:
            bad.append("Designed by: Claude or Codex, then the model (the challenge comes from the other vendor)")
        if len(rounds) < 2:
            bad.append(f"challenge: 2 rounds by another vendor than the designer, each with what it found, at 8+ points or when it can't be undone ({len(rounds)} so far)")
        elif not all(r[3] for r in other if r[0] == rounds[0]):
            bad.append(f"challenge round {rounds[0]}: What changed: the designer revises before the next round")
    return bad + beyond_gaps(p, t) + plan_gaps(p, t)


def second_gaps(t, wt, head, bv, branch, base):
    """Two builds: a second Maker from another vendor, on its own branch, blind to the first. Its branch never merges."""
    if not raw(t, "Second build"):
        return ["Second build: two builds are needed (it can't be undone, or the right answer is unclear): the second Maker's agent, model, branch and commit"]
    sv, sb, sc = second_build(t)
    bad = []
    if not sv or sv == vendor(raw(t, "Builder")) or not bv:
        bad.append("Second build: from another vendor than the builder (Claude or Codex first)")
    if not sb or sb == branch:
        bad.append("Second build: its own branch, never the first build's")
    if not sc:
        bad.append("Second build: the commit of the second build")
    elif head and not git_ok(wt, "cat-file", "-e", f"{sc}^{{commit}}"):
        bad.append(f"Second build: commit {sc} is not in the worktree's repository: fetch its branch")
    elif head and (git_ok(wt, "merge-base", "--is-ancestor", sc, "HEAD") or git_ok(wt, "merge-base", "--is-ancestor", "HEAD", sc)):
        bad.append(f"Second build: {sc} and the first build {head} are not blind to each other (one holds the other's commit)")
    elif head:
        ref = next((r for r in (f"refs/heads/{sb}", f"refs/remotes/origin/{sb}") if sb and git_ok(wt, "rev-parse", "--verify", "-q", f"{r}^{{commit}}")), None)
        main = default_ref(wt, base)
        if not ref:
            bad.append(f"Second build: no branch {sb or '(none named)'} in the worktree's repository: fetch the second Maker's branch")
        elif not git_ok(wt, "merge-base", "--is-ancestor", sc, ref):
            bad.append(f"Second build: {sc} is not on {sb}")
        elif main and git_ok(wt, "merge-base", "--is-ancestor", sc, main):
            bad.append(f"Second build: {sc} is on {base}, so it is not a build of its own")
        elif main and git_ok(wt, "diff", "--quiet", subprocess.run(["git", "merge-base", sc, main], cwd=wt, capture_output=True, text=True).stdout.strip() or sc, sc):
            bad.append(f"Second build: {sc} changes nothing from {base}, so it is not a build of its own")
    return bad


def compare_gaps(t, wt, head):
    """The same real inputs through the old and new version, and both builds when there are two; each difference intended or fixed."""
    v, bad = raw(t, "Compared"), []
    if first_word(v) in NOT_DONE:
        bad.append("Compared: the same real inputs (a masked copy, never committed) through the old and new version, and through both builds when there are two; "
                   "or nothing to compare, with the reason")
    elif v.lower().startswith("nothing to compare"):
        rest = re.sub(r"nothing to compare|no old version", " ", v.lower())
        if two_builds(t):
            bad.append("Compared: two builds always compare: run the same real inputs through both, and through the old version when there is one")
        elif "no old version" not in v.lower() or len(re.findall(r"[a-z]+", rest)) < 3:
            bad.append("Compared: nothing to compare is allowed only for one build with no old version and the reason: 'nothing to compare: no old version, <why>'")
    for r in [(r + [""] * 4)[:4] for r in item_rows(t, DIFFS) if r and any(c.strip() for c in r)]:
        kind = first_word(r[2])
        if kind == "intended" and first_word(r[3]) not in NOT_DONE:
            continue
        if kind == "fixed" and COMMIT.fullmatch(r[3]) and head and git_ok(wt, "merge-base", "--is-ancestor", r[3], "HEAD"):
            continue
        bad.append(f"difference '{r[0] or r[1]}': unexplained: intended, with the plan line or owner answer that says so, or fixed, with the commit of the fix on this branch")
    return bad


def bug_gaps(f, t, iid, commit, branch):
    """A bug fix's new test failed on the commit before the fix and passes at it, and the attacker says it failed because of the bug."""
    cmd = raw(t, "Bug fix test")
    if not cmd or re.match(r"none\b", cmd.lower()):
        return [f"Bug fix test: {branch} is a fix, so name the command that runs its new test"] if branch.startswith("fix/") else []
    log = f.parent / f"{iid}-proof" / "bug-fix-test.log"
    text = header(log)
    before = re.search(r"^Exit code before the fix: (-?\d+)$", text, re.M)
    bad = []
    if not (commit and text.startswith(f"Commit: {commit}\n") and f"\nCommand: {cmd}\n" in text and before and int(before.group(1)) != 0
            and "\nExit code at the fix: 0\n" in text):
        bad.append(f"Bug fix test: no run of '{cmd}' on {commit or 'the proved commit'} that failed on the commit before the fix and passes at the fix: run prove again")
    if first_word(raw(t, "Failed because of the bug")) != "yes":
        bad.append("Failed because of the bug: the attacker's yes that the new test failed on the commit before the fix because of the bug, not an import or a crash")
    return bad


def header(log):
    """A log's header, before its first blank line: what prove ran and its exit codes, never the output that follows."""
    return log.read_text(encoding="utf-8", errors="replace").split("\n\n", 1)[0] + "\n" if log.is_file() else ""


def build_gaps(p, f, t, tree=None):
    slug, iid = p.name, re.search(r"[A-Z]+-\d+", f.name).group()
    pts, undo, bv = number(raw(t, "Points")), yes_no(t, "Can be undone"), vendor(raw(t, "Builder"))
    bad, ov = design_gaps(p, t), (p / "overview.md").read_text(encoding="utf-8")
    if not bv:
        bad.append("Builder: Claude or Codex, then model and effort (process/agents.md)")
    if pts > SMALL and not raw(t, "Rough version shown"):
        bad.append("Rough version shown to the owner: what was shown, where and when")
    slices = [r for r in item_rows(t, SLICES) if any(r)]
    if not slices:
        bad.append("slices: grade each slice against its criteria before the next; the first is a thin version end to end")
    for r in [(r + [""] * 4)[:4] for r in slices]:
        grade = first_word(r[2])
        if grade != "pass":
            bad.append(f"slice {r[0]}: graded fail" if grade == "fail" else f"slice {r[0]}: no grade")
        elif not r[3]:
            bad.append(f"slice {r[0]}: no output (the run output that shows the grade)")
    rows = criteria(t)
    need = 3 if yes_no(t, "Output comes from a model") == "yes" else 2
    for r in rows:
        ext = PROOF_KINDS.get(r[2].lower(), "")
        want, log = f"{iid}-proof/{r[0]}{ext}", f.parent / f"{iid}-proof" / f"{r[0]}.log"
        text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
        runs = re.search(r"^Passes needed in a row: (\d+)$", text, re.M)
        shot = f.parent / want
        real = shot.is_file() and (ext != ".png" or shot.read_bytes()[:8] == PNG)
        if r[4].lower() != "pass":
            bad.append(f"{r[0]}: no passing run; run 'python3 -I tools/spiral.py prove {slug} {iid}'")
        elif r[3] != want or not real or not runs or not all(s in text for s in (f"Criterion: {r[0]}\n", f"Commit: {r[5]}\n", f"Text: {r[1]}\n",
                                                                                f"Command: {raw(ov, 'Acceptance test command')}\n")):
            bad.append(f"{r[0]}: proof file '{r[3]}' is not the one prove made on {r[5] or 'this commit'}: run prove again")
        elif int(runs.group(1)) < need or text.count(": exit code 0\n") < need:
            bad.append(f"{r[0]}: proved with {runs.group(1)} runs; it needs {need} passes in a row on one commit: run prove again")
    commits = {r[5] for r in rows}
    commit = commits.pop() if len(commits) == 1 else ""
    if rows and not commit:
        bad.append("the criteria did not all run on one commit: run prove again")
    wt = Path(tree) if tree else item_tree(slug, f, iid)
    head = subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], cwd=wt, capture_output=True, text=True).stdout.strip() if wt.is_dir() else ""
    changed, branch = [], ""
    if not head:
        bad.append(f"No worktree at {wt}: pass the worktree path: advance {slug} {iid} <worktree>")
    else:
        if commit and head != commit:
            bad.append(f"the worktree is at {head}, not the proved commit {commit}: run prove again")
        branch = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=wt, capture_output=True, text=True).stdout.strip()
        if branch.startswith("spike/"):
            bad.append(f"the worktree is on {branch}: a prototype's spike branch never proves or merges; build on the item's own branch")
        if branch and branch == second_build(t)[1]:
            bad.append(f"the worktree is on {branch}, the second build's branch, which never proves or merges")
        changed = scan_diff(wt, field(ov, "Default branch") or "main")[2]
    scan = raw(t, "Secret scan")
    log = f.parent / f"{iid}-proof" / "secret-scan.log"
    logged = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    if commit and not (logged.startswith(f"Commit: {commit}\n") and logged.rstrip().endswith("\n\nclean")):
        scan = f"the scan log {log.name} does not say clean at {commit}"
    if not commit or not scan.startswith(f"clean at {commit}"):
        bad.append(f"Secret scan: {scan or 'not run'}; prove scans the branch's diff and must find it clean on the proved commit")
    blob = lambda c: (git("rev-parse", "--short=12", f"HEAD:{c}", cwd=wt) if git_ok(wt, "cat-file", "-e", f"HEAD:{c}") else "deleted") if head else ""
    agreed = {r[0] for r in [(r + [""] * 4)[:4] for r in item_rows(t, CHANGED)] if r[0] and r[1] and first_word(r[2]) == "yes" and r[3] == blob(r[0])}
    bad += [f"{c}: changed existing test needs its reason and the reviewer's yes on its current version (prove writes the version)" for c in sorted(set(changed) | {r[0] for r in item_rows(t, CHANGED) if r and r[0]}) if c not in agreed]
    checked = header(f.parent / f"{iid}-proof" / "check.log")
    if commit and not (checked.startswith(f"Commit: {commit}\n") and f"\nCommand: {raw(ov, 'Check command')}\n" in checked
                       and "\nExit code: 0\n" in checked and "\nChanged tracked files: no\n" in checked):
        bad.append(f"check command: '{raw(ov, 'Check command')}' did not pass on the proved commit {commit}, leaving tracked files as they were; "
                   f"prove runs it (see {iid}-proof/check.log)")
    bad += bug_gaps(f, t, iid, commit, branch)
    if two_builds(t):
        bad += second_gaps(t, wt, head, bv, branch, field(ov, "Default branch") or "main")
    bad += compare_gaps(t, wt, head)
    rb = raw(t, "Rollback tried")
    if first_word(rb) in NOT_DONE or ROLLBACK_BAD.search(rb):
        bad.append("Rollback tried: the date, how and the result of rolling it back once, and it worked")
    ow = raw(t, "Old version wrote")
    if yes_no(t, "Schema changes") == "yes" and (first_word(ow) in NOT_DONE or DATA_LOST.search(ow)):
        bad.append("Old version wrote and no new data was lost: the schema changes, so write with the old version once and check nothing new is lost")
    ev = raw(t, "Evals")
    below = [m for m in re.finditer(r"(\d+(?:\.\d+)?)%? of (\d+(?:\.\d+)?)%?", ev) if float(m.group(1)) < float(m.group(2))]
    if yes_no(t, "Output comes from a model") == "yes" and ("pass" not in re.findall(r"[a-z]+", ev.lower()) or EVAL_BAD.search(ev) or below):
        bad.append("Evals: the output comes from a model, so the evals must pass (eval set version and result against its threshold, for example 'v3, 95% of 90% pass')")
    gone = set(re.findall(r"D\d+", raw(t, "Rolled back in")))
    if gone:
        bad_commits = {c[:7] for d in deploy_rows(p) if d["Deploy"] in gone for c in (d.get("Commit", ""), d["commits"].get(iid, "")) if c}
        if commit and commit[:7] in bad_commits:
            bad.append(f"the proved commit {commit} is the one rolled back in {', '.join(sorted(gone))}: fix it on a new commit, then prove and review again")
        if first_word(raw(t, "Lesson")) in NOT_DONE:
            bad.append(f"Lesson: it was rolled back in {', '.join(sorted(gone))}; name the test or eval case that now holds its failing case")
    rc = raw(t, "Commit reviewed")
    if not commit or len(rc) < 7 or not (rc.startswith(commit) or commit.startswith(rc)):
        bad.append(f"review: the commit reviewed ({rc or 'empty'}) is not the proved commit ({commit or 'none'})")
    revs = [r for r in item_rows(t, REVIEWERS) if r and r[0] and vendor(r[0])]
    if not bv or not any(vendor(r[0]) and vendor(r[0]) != bv for r in revs):
        bad.append("review: at least one reviewer from the other vendor than the builder, in a new session (process/agents.md)")
    if undo == "no" and len({" ".join(r[0].lower().replace(",", " ").split()) for r in revs}) < 3:
        bad.append("review: the full review panel of 3 (process/agents.md) when it can't be undone")
    if undo == "yes" and any(len(r) > 1 and first_word(r[1]) == "no" for r in revs):
        bad.append("a reviewer says it can't be undone: mark 'Can be undone' no, and it waits for the owner to name it in a go")
    for label, worse in (("Given to the reviewer", GIVEN_BAD), ("Tried and compared", TRIED_BAD)):
        v = raw(t, label)
        if not v or worse.search(v):
            bad.append(f"{label}: the review records it ({'the request, plan, criteria, reference and commit, never the Maker notes' if worse is GIVEN_BAD else 'what the reviewer ran and compared'})")
    if first_word(raw(t, "Cases listed before the diff")) in NOT_DONE:
        bad.append("Cases listed before the diff: the attacker lists its own cases before it opens the diff or the Maker's tests, and says where they are")
    rows = hits(t)
    if [r for r in item_rows(t, FINDINGS) if r and not r[0] and any(c.strip() for c in r)]:
        bad.append("a hit with no ID: the attacker gives each hit its own ID")
    bad += round_log(f, iid, t)
    ids = [r[0] for r in rows]
    bad += [f"{i}: two hits share this ID; the attacker gives each hit its own" for i in sorted({i for i in ids if ids.count(i) > 1})]
    for i, at in sorted(serious_log(f, iid, rows).items()):
        r = next((r for r in rows if r[0] == i), None)
        if not r or not serious(r):
            bad.append(f"{i} was serious: only the attacker sets it, and the Maker can't lower or remove it")
        elif at and not (r[5] == at or same(r[5], at)):
            bad.append(f"{i} was found on {at}: Found on stays as the attacker wrote it")
    rnd, allowed, open_, kind, accepted = round_state(p, t)
    for r in rows:
        if first_word(r[4]) in NOT_DONE:
            bad.append(f"{r[0]}: a hit comes with a failing test (the test that fails because of it)")
        if not COMMIT.fullmatch(r[5]):
            bad.append(f"{r[0]}: Found on: the commit the attacker found it on")
        if not serious(r):
            continue
        if not r[6]:
            if r[0] not in accepted:
                bad.append(f"{r[0]}: serious and not fixed")
        elif not COMMIT.fullmatch(r[6]):
            bad.append(f"{r[0]}: 'Fixed in' must be the commit of the fix, not '{r[6]}'")
        elif head and not (git_ok(wt, "merge-base", "--is-ancestor", r[6], "HEAD") and (not r[5] or git_ok(wt, "merge-base", "--is-ancestor", r[5], r[6]))):
            bad.append(f"{r[0]}: 'Fixed in' {r[6]} is not a commit on this branch after {r[5] or 'the hit'}")
        elif r[5] and (r[6].startswith(r[5][:7]) or r[5].startswith(r[6][:7])):
            bad.append(f"{r[0]}: fixed on the commit it was found on; the attacker only lists, and the fix is a separate pass on a later commit")
    bad += budget_gaps(p, t)
    why = owner_decides(p, t)
    if not rnd:
        bad.append("Round: 1 or 2")
    elif kind == "stop":
        bad.append(f"the owner's call after round 2 is stop: run stop {slug} {iid} <who> <why>")
    elif kind == "cut":
        bad.append(f"the owner's call after round 2 is cut the scope: run send-back {slug} {iid} <who> <why>, which takes it back to design")
    elif why:
        bad.append(f"{why}: the owner decides (fix more, cut the scope, accept naming each hit, or stop), in their words in quotes with their name and when, "
                   f"on 'Owner's call after round 2'" + (f"; open: {', '.join(open_)}" if open_ else ""))
    return bad


def budget_gaps(p, t):
    limit = number(field((p / "overview.md").read_text(encoding="utf-8"), "Effort budget per item"))
    if limit and effort_total(t) > limit and not over_budget_yes(t):
        return [f"over the effort budget ({effort_total(t)} of {limit} units): the owner's yes on the 'Over budget?' line first"]
    return []


def release_stages(p):
    """The product's release stages; one stage when the line is empty. Prose is refused, never ignored."""
    v = raw((p / "overview.md").read_text(encoding="utf-8"), "Release stages")
    if not v:
        return ["production"], ""
    names = [x.strip().lower() for x in v.split(",")]
    if len(set(names)) < len(names):
        return [], f"products/{p.name}/overview.md: Release stages names a stage twice ('{v[:60]}'): the owner names each stage once"
    if all(re.fullmatch(r"[a-z0-9][a-z0-9 -]{0,30}", x) and len(x.split()) <= 3 for x in names):
        return names, ""
    return [], (f"products/{p.name}/overview.md: Release stages is not a comma separated list of stage names ('{v[:60]}'): "
                "the owner writes it as one, for example 'staging, production', or empties it for one deploy (process/1-item.md, Ship)")


def deploy_rows(p):
    f = p / "deploys.md"
    if not f.exists():
        return []
    t = f.read_text(encoding="utf-8")
    head = next((line for line in t.splitlines() if line.startswith(DEPLOYS)), "")
    keys = deploy_keys(head)
    out = []
    for r in item_rows(t, DEPLOYS):
        d = dict(zip(keys, (r + [""] * len(keys))[:len(keys)]))
        d["Deploy"], d["Stage"] = d.get("Deploy", ""), d.get("Stage", "").lower()
        d["items"] = set(re.findall(r"[A-Z]+-\d+", d.get("Items", "")))
        d["commits"] = dict(re.findall(r"([A-Z]+-\d+)\s+([0-9a-f]{7,40})", d.get("Items", "")))
        d["named"] = set(re.findall(r"[A-Z]+-\d+", d.get(keys[5], "") if len(keys) > 5 else ""))
        d["Result"] = d.get("Result", "")
        out.append(d)
    return out


def deploy_keys(head):
    """Header cells without their hint in brackets: 'Items (ID and commit)' is read as Items."""
    return [re.sub(r"\s*\(.*?\)$", "", c.strip()) for c in head.strip().strip("|").split("|")]


def set_deploy(p, did, cells):
    f = p / "deploys.md"
    t = f.read_text(encoding="utf-8")
    keys = deploy_keys(next(line for line in t.splitlines() if line.startswith(DEPLOYS)))
    rows = [[cells.get(k, (r + [""] * len(keys))[n]) for n, k in enumerate(keys)] if r and r[0] == did else r for r in item_rows(t, DEPLOYS)]
    f.write_text(put_rows(t, DEPLOYS, rows), encoding="utf-8")


def setbacks(p):
    """Rollbacks and incidents with when each happened: they turn release approval back on and cancel deploys still waiting."""
    out = []
    for d in deploy_rows(p):
        if first_word(d["Result"]).startswith("roll"):
            at = when(d["Result"]) or parse_when(d.get("Checked at")) or parse_when(d.get("Go at"))
            out.append((f"rollback in {d['Deploy']}", at or datetime.datetime.max))
    for kind, i, path, s in items(p):
        if kind == "incident":
            m = re.search(r"Declared at:[ \t]*(.*)$", path.read_text(encoding="utf-8"), re.M)
            at = when(m.group(1)) if m and DATE.search(m.group(1)) else when(path.name[:10])
            out.append((f"incident {i}", at or datetime.datetime.max))
    return out


def release_asks(p):
    """Why the product's release approval asks the owner; empty only when it is off and every condition holds (process/1-item.md, Approval switches)."""
    ov = (p / "overview.md").read_text(encoding="utf-8")
    off, why = switch(p, "Release approval")
    asks = [why] if off is None else []
    if not raw(ov, "Check command"):
        asks.append("no Check command in the overview")
    stages, err = release_stages(p)
    if err or "staging" not in stages:
        asks.append("no staging stage in Release stages")
    words = "|".join([r"releas", r"deploy", r"go live", r"launch"] + [rf"\b{re.escape(s)}\b" for s in stages])
    for n, line in enumerate(ov.splitlines(), 1):
        if re.search(words, line, re.I) and not re.match(r"- (Release approval|Release stages|Merging deploys by itself)\b", line):
            asks.append(f"overview.md:{n} names releasing or deploying, or a release stage, and a person's rule wins until the owner rewrites it")
    if off is not None:
        asks += [f"{what} came after release approval was turned off ({off:{WHEN}}): it is on again until the owner turns it off again"
                 for what, at in setbacks(p) if at >= off]
    asks += [f"incident {i} is open" for k, i, path, s in items(p) if k == "incident" and s != "closed"]
    return asks + lessons_missing(p)


def partner(rows, d, stages):
    """The staging row of the same go, when d is its production row and staging comes right before production: one go covers staging, then production."""
    prev = next((r for r in rows if number(r["Deploy"]) == number(d["Deploy"]) - 1), None)
    if d["Stage"] == "production" and stages[stages.index("production") - 1:stages.index("production")] == ["staging"] and prev and prev["Stage"] == "staging" and all(prev.get(k) == d.get(k) for k in ("Go by", "Go at", "Items")):
        return prev
    return None


def cancelled(p, d, rows, backs=None):
    """Why a deploy row with no Result no longer stands, or ''."""
    if d["Result"]:
        return ""
    at = parse_when(d.get("Go at"))
    for what, t in setbacks(p) if backs is None else backs:
        if at and t >= at:
            return what
    e = partner(rows, d, release_stages(p)[0])
    if e and e["Result"] and first_word(e["Result"]) != "ok":
        return f"{e['Deploy']} ({e['Stage']}) of the same go: {e['Result']}"
    if d.get("Go by", "").strip().lower() == "off" and release_asks(p):
        return "release approval, which asks again"
    return ""


def item_deploys(p, iid, t, rows=None):
    """The item's deploys since its last rollback, without rows closed as not deployed or cancelled, or still open on a commit that is no longer
    its proved commit: those items get a new go."""
    last = max((number(d) for d in re.findall(r"D\d+", raw(t, "Rolled back in"))), default=0)
    rows = deploy_rows(p) if rows is None else rows
    backs, proved = setbacks(p), proved_commit(t)
    return [d for d in rows if iid in d["items"] and number(d["Deploy"]) > last and first_word(d["Result"]) != "not" and not cancelled(p, d, rows, backs)
            and (d["Result"] or same(d["commits"].get(iid, ""), proved))]


def waiting_for_go(p, stages):
    """Items at ship and the release stage each is at: {ID: (stage, can be undone, waits for its go)}."""
    out = {}
    for kind, i, path, s in items(p):
        if kind != "item" or s != "ship":
            continue
        t = path.read_text(encoding="utf-8")
        mine = item_deploys(p, i, t)
        for st in stages:
            rows = [d for d in mine if d["Stage"] == st]
            if rows and stage_done(p, rows[-1], t):
                continue
            out[i] = (st, yes_no(t, "Can be undone"), not rows)
            break
    return out


def meets(expected, seen):
    """Number checks where the expected value is a plain bound; anything else is left to the As expected cell."""
    e, s = re.search(r"(-?\d+(?:\.\d+)?)", expected), re.search(r"(-?\d+(?:\.\d+)?)", seen)
    if not (e and s):
        return True
    a, b, low = float(e.group(1)), float(s.group(1)), expected.lower()
    if re.search(r"at least|or more|minimum|\bmin\b|>=", low):
        return b >= a
    if re.search(r"at most|or less|or fewer|maximum|\bmax\b|<=", low):
        return b <= a
    if re.search(r"\bunder\b|below|less than|fewer than|<", low):
        return b < a
    if re.search(r"\bover\b|above|more than|>", low):
        return b > a
    if re.search(r"\bexactly\b|\bequals?\b|==|^\s*=", low):
        return b == a
    return True


def stage_done(p, d, t):
    """The deploy is checked, read and ok, and every expected value of the item was seen there and is as expected."""
    values = stage_values(t, d)
    return bool(all(d.get(k) for k in ("Commit", "Checked at", "Values seen")) and first_word(d["Result"]) == "ok" and not read_gap(d) and values
                and all(r[3] and first_word(r[4]) == "yes" and meets(r[2], r[3]) for r in values))


def stage_values(t, d):
    """The values deploy d is judged by: its own copy once the next stage passed can-deploy, else the item's values, read after d's check."""
    vals = [(r + [""] * 5)[:5] for r in item_rows(t, VALUES) if r and r[0]]
    copy = [(r + [""] * 4)[:4] for r in item_rows(t, STAGED) if r and r[0] == d["Deploy"]]
    expected = {r[0]: r[2] for r in vals}
    return [[r[1], "", expected.get(r[1], ""), r[2], r[3]] for r in copy] if copy else vals


def stage_copy(t, b):
    """At can-deploy's yes: the item's values go to the earlier stage's deploy b, once, and the item reads its values again for this deploy."""
    vals = [(r + [""] * 5)[:5] for r in item_rows(t, VALUES) if r and r[0]]
    if b and vals and not [r for r in item_rows(t, STAGED) if r and r[0] == b["Deploy"]]:
        if not has_table(t, STAGED):
            t = re.sub(rf"^({re.escape(VALUES)}.*\n\|-.*\n(?:\|.*\n)*)", lambda m: m.group(1) + "\n" + STAGED_TABLE, t, count=1, flags=re.M)
        t = put_rows(t, STAGED, [r for r in item_rows(t, STAGED) if r and r[0]] + [[b["Deploy"], r[0], r[3], r[4]] for r in vals])
    return put_rows(t, VALUES, [r[:3] + ["", ""] for r in vals]) if vals else t


def read_gap(d):
    """Why the row's Values seen time does not hold: it needs a time later than Checked at and not in the future."""
    seen, checked = STAMP.search(d.get("Values seen", "")), parse_when(d.get("Checked at"))
    at = parse_when(seen.group()) if seen else None
    if not at or not checked or at <= checked:
        return f"Values seen needs the time they were read (YYYY-MM-DD HH:MM), later than Checked at {d.get('Checked at') or '(empty)'}"
    if at > now():
        return f"Values seen at {seen.group()} is in the future: write the time they were read"
    if not re.sub(r"\b(read|at|on|seen)\b|[\W_]", "", STAMP.sub("", d.get("Values seen", "")), flags=re.I):
        return "Values seen holds only the time: write what was read, with the time"
    return ""


def ship_gaps(p, iid, t):
    stages, err = release_stages(p)
    if err:
        return [err]
    bad, mine, owner, undo = [], item_deploys(p, iid, t), owner_of(p).strip().lower(), yes_no(t, "Can be undone")
    for d in mine:
        by = d.get("Go by", "").strip().lower()
        if by == "off":
            if undo != "yes":
                bad.append(f"{d['Deploy']}: go off, but {iid} can't be undone; only the owner's go names it")
        elif by != owner:
            bad.append(f"{d['Deploy']}: go by {d.get('Go by') or 'nobody'}, who is not the product owner ({owner_of(p)}); only the owner's go counts")
        if undo != "yes" and iid not in d["named"]:
            bad.append(f"{d['Deploy']}: {iid} can't be undone and is not named in this go")
    if not_safe(t) and [d for d in mine if not d["Result"]]:
        bad.append(f"Safety check: DevOps says not safe: write not deployed in the Result of {', '.join(d['Deploy'] for d in mine if not d['Result'])}, then advance sends it back to build")
    for st in stages:
        rows = [d for d in mine if d["Stage"] == st]
        if not rows:
            bad.append(f"{st}: no go yet; the owner says go for it (inbox), and go records it")
            break
        d = rows[-1]
        missing = [k for k in ("Go by", "Go at", "Commit", "Checked at", "Values seen", "Result") if not d.get(k)]
        if missing or first_word(d["Result"]) != "ok":
            bad.append(f"{d['Deploy']} ({st}): fill {', '.join(missing) or 'Result'} in deploys.md (can-deploy writes Commit and Checked at); Result is ok, rolled back or not deployed")
            break
        if read_gap(d):
            bad.append(f"{d['Deploy']} ({st}): {read_gap(d)}")
            break
    values = [(r + [""] * 5)[:5] for r in item_rows(t, VALUES) if r and r[0]]
    if not values:
        bad.append("expected real values: at least one, read after the deploy")
    bad += budget_gaps(p, t)
    unseen = [r[0] for r in values if not r[3]]
    if unseen:
        bad.append(f"expected real values: fill 'Seen after deploy' for {', '.join(unseen)}")
    for r in values:
        if r[3] and first_word(r[4]) == "yes" and not meets(r[2], r[3]):
            bad.append(f"{r[0]}: seen {r[3]}, expected {r[2]}: not as expected, so it is rolled back under the same go")
        if r[3] and first_word(r[4]) != "yes":
            bad.append(f"{r[0]}: As expected is '{r[4] or 'empty'}'; a value that is not as expected is rolled back under the same go (process/1-item.md, Ship)")
    if not number(raw(t, "Actual points")):
        bad.append("Actual points: the builder records them")
    if not raw(t, "Lesson"):
        bad.append("Lesson: the test, check or eval case that now holds it, or none")
    return bad


def clear(t, design=False):
    """What a new commit makes stale: proof, the attack, test approvals, evals, the compare and the safety check; the plan and the hits too back at design."""
    if has_table(t, CRITERIA):
        t = put_rows(t, CRITERIA, [r[:4] + ["", ""] for r in criteria(t)])
    if has_table(t, CHANGED):
        t = put_rows(t, CHANGED, [[r[0], r[1], "", r[3]] for r in [(r + [""] * 4)[:4] for r in item_rows(t, CHANGED)] if r[0]])
    if has_table(t, VALUES):
        t = put_rows(t, VALUES, [r[:3] + ["", ""] for r in [(r + [""] * 5)[:5] for r in item_rows(t, VALUES)] if r[0]])
    for header in (REVIEWERS, DIFFS) + ((FINDINGS,) if design else ()):
        if has_table(t, header):
            t = put_rows(t, header, [])
    for label in ("Commit reviewed", "Given to the reviewer", "Cases listed before the diff", "Tried and compared", "Failed because of the bug", "Round",
                  "Owner's call after round 2", "Evals", "Compared", "Safety check", "Secret scan") + (("Plan approved",) if design else ()):
        t = setv(t, label, "")
    return t


def advance_item(p, iid, f, tree=None):
    t = f.read_text(encoding="utf-8")
    cur = stage_of(t)
    if cur not in ITEM_STAGES:
        fail(f"{f.relative_to(ROOT).as_posix()} has no valid '- Stage:' line ({', '.join(ITEM_STAGES)}).")
    if cur in ("done", "stopped"):
        fail(f"{iid} is already {cur}.")
    if cur == "ship":
        mine = item_deploys(p, iid, t)
        rolled = [d["Deploy"] for d in mine if first_word(d["Result"]).startswith("roll")]
        if rolled:
            gone = ", ".join(([raw(t, "Rolled back in")] if raw(t, "Rolled back in") else []) + rolled)
            t = re.sub(r"^- Rolled back in:.*\n", "", t, flags=re.M)
            t = re.sub(r"^- Stage: ship", f"- Stage: build\n- Rolled back in: {gone}", t, count=1, flags=re.M)
            f.write_text(setv(clear(t), "Lesson", ""), encoding="utf-8")
            fresh_attack(f, iid)
            print(f"{iid}: ship -> build (rolled back in {', '.join(rolled)}). Its proof, attack, test approvals, evals, compare and safety check are cleared. "
                  "Its failing case becomes a test or eval case on the Lesson line before agents merge again.")
            return
        if not_safe(t) and not [d for d in mine if not d["Result"] or first_word(d["Result"]) == "ok"]:
            why = raw(t, "Safety check")
            t = re.sub(r"^- Stage: ship", f"- Stage: build\n- Sent back: ship -> build, DevOps, {TODAY}: {why}", t, count=1, flags=re.M)
            f.write_text(clear(t), encoding="utf-8")
            fresh_attack(f, iid)
            print(f"{iid}: ship -> build (DevOps says {why}). Fix it on a new commit, then prove, the attack and the safety check again.")
            return
    bad = design_gaps(p, t) if cur == "design" else build_gaps(p, f, t, tree) if cur == "build" else ship_gaps(p, iid, t)
    if bad:
        print(f"{iid} stays at {cur}. Missing:")
        for b in bad:
            print(f"  - {b}")
        sys.exit(1)
    nxt = ITEM_STAGES[ITEM_STAGES.index(cur) + 1]
    set_stage(f, nxt)
    print(f"{iid}: {cur} -> {nxt}")
    if nxt == "ship":
        print(f"Next: DevOps's safety check on the proved commit, can-merge {p.name} {iid} (an agent merges only on its yes), then the release approval (inbox).")


def send_back(slug, item_id, who=None, *why):
    """Ship goes back to build before a deploy; build goes back to design. Clears what the step back makes stale."""
    p, kind, f = find_item(slug, item_id)
    if kind != "item":
        fail(f"{item_id} is a {kind}; send-back is for items.")
    if not (who or "").strip() or not " ".join(why).strip():
        fail(f"send-back needs who and why: send-back {slug} {item_id} <who> <why>")
    t = f.read_text(encoding="utf-8")
    cur, rows = stage_of(t), hits(t)
    lowered = [i for i in serious_log(f, item_id, rows) if not any(r[0] == i and serious(r) for r in rows)]
    if lowered:
        fail(f"{', '.join(lowered)} was serious: only the attacker sets it, and the Maker can't lower or remove it; put it back first")
    if cur not in ("build", "ship"):
        fail(f"{item_id} is at {cur}; send-back works at build and ship (ship goes back to build before a deploy, build goes back to design).")
    if cur == "ship":
        mine = item_deploys(p, item_id, t)
        out = [d for d in mine if d["Result"]]
        if out:
            fail(f"{item_id} was deployed in {out[-1]['Deploy']}: roll it back instead (process/1-item.md, Ship)")
        waiting = [d for d in mine if not d["Result"]]
        if waiting:
            fail(f"{waiting[0]['Deploy']} waits to deploy {item_id}: write not deployed in its Result first")
        nxt = "build"
    else:
        rnd, allowed, open_, kind_, accepted = round_state(p, t)
        decide = owner_decides(p, t)
        if kind_ == "stop":
            fail(f"the owner's call after round 2 is stop: run stop {slug} {item_id} <who> <why>")
        if kind_ == "fix more":
            fail("the owner's call after round 2 is fix more: one more round at build; back to design needs their cut the scope")
        if decide:
            fail(f"{decide}: the owner decides first (fix more, cut the scope, accept naming each hit, or stop); cut the scope sends it back to design")
        nxt = "design"
    t = clear(t, design=nxt == "design")
    t = re.sub(r"^- Stage: \w+", lambda m: f"- Stage: {nxt}\n- Sent back: {cur} -> {nxt}, {who}, {TODAY}: {' '.join(why)}", t, count=1, flags=re.M)
    f.write_text(t, encoding="utf-8")
    fresh_attack(f, item_id, design=nxt == "design")
    print(f"{item_id}: {cur} -> {nxt}. Cleared the proof, the attack, test approvals, evals, the compare and the safety check"
          + (", the plan approval and the hits: the owner approves the new plan." if nxt == "design" else "."))


def git_ok(wt, *args):
    return subprocess.run(["git", *args], cwd=wt, capture_output=True).returncode == 0


def default_ref(wt, base):
    return next((r for r in (f"origin/{base}", base) if git_ok(wt, "rev-parse", "--verify", "-q", f"{r}^{{commit}}")), None)


def scan_diff(wt, base):
    """Secrets added on the branch, and existing test files it changed, against the default branch."""
    ref = default_ref(wt, base)
    if not ref:
        return None, [], []
    res = subprocess.run(["git", "-c", "core.quotepath=off", "diff", "--unified=0", "--no-color", f"{ref}...HEAD"], cwd=wt, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode:
        return None, [], []
    diff = res.stdout
    hits_, path, line_no = [], None, 0
    for line in diff.splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("@@"):
            line_no = number(re.search(r"\+(\d+)", line).group(1))
        elif line.startswith("+") and path:
            hits_ += [f"{path}:{line_no} {name}" for name, pat in SECRETS if pat.search(line[1:])]
            line_no += 1
    status = subprocess.run(["git", "-c", "core.quotepath=off", "diff", "--name-status", f"{ref}...HEAD"], cwd=wt, capture_output=True, text=True).stdout
    changed = sorted({parts[1] for parts in (s.split("\t") for s in status.splitlines()) if len(parts) > 1 and parts[0][:1] in "MDR" and TEST_FILE.search(parts[1])})
    return ref, hits_, changed


def bug_test(wt, sha, base, cmd, log):
    """A bug fix's new test on the commit before the fix, with the branch's new or changed test files, then at the fix: it must fail, then pass.
    Limits: a test that fails only because it imports code the fix adds counts as failing, and an assertion failure looks the same as a crash.
    The attacker confirms it failed because of the bug (Failed because of the bug)."""
    import tempfile
    files, before, out_before = [], None, "not run: the branch shares no commit with the default branch"
    if base:
        names = subprocess.run(["git", "-c", "core.quotepath=off", "diff", "--name-status", f"{base}...HEAD"], cwd=wt, capture_output=True, text=True).stdout
        files = [parts[-1] for parts in (s.split("\t") for s in names.splitlines()) if len(parts) > 1 and parts[0][:1] in "AMR" and TEST_FILE.search(parts[-1])]
    tmp = Path(tempfile.mkdtemp(prefix="spiral-bug-"))
    there = tmp / "before"
    try:
        if base:
            r = subprocess.run(["git", "worktree", "add", "--detach", str(there), base], cwd=wt, capture_output=True, text=True)
            if r.returncode:
                out_before = f"not run: {r.stderr.strip()}"
            else:
                if files:
                    subprocess.run(["git", "checkout", sha, "--", *files], cwd=there, capture_output=True, text=True)
                res = subprocess.run(cmd, shell=True, cwd=there, capture_output=True, text=True)
                before, out_before = res.returncode, res.stdout + res.stderr
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(there)], cwd=wt, capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)
        subprocess.run(["git", "worktree", "prune"], cwd=wt, capture_output=True)
    res = subprocess.run(cmd, shell=True, cwd=wt, capture_output=True, text=True)
    log.write_text(f"Commit: {sha}\nCommit before the fix: {base or 'none'}\nCommand: {cmd}\nTest files taken from the fix: {', '.join(files) or 'none'}\n"
                   f"Exit code before the fix: {before if before is not None else 'not run'}\nExit code at the fix: {res.returncode}\n\n"
                   f"--- before the fix ---\n{out_before}\n--- at the fix ---\n{res.stdout}{res.stderr}", encoding="utf-8")
    if before is None:
        print(f"bug fix test: {out_before}")
    elif before == 0:
        print(f"bug fix test: did not fail on the commit before the fix ({base}): the new test must show the bug")
    elif res.returncode:
        print(f"bug fix test: does not pass at the fix ({sha}, exit code {res.returncode})")
    else:
        print(f"bug fix test: failed on the commit before the fix ({base}, exit code {before}) and passes at {sha}")
    return before not in (None, 0) and res.returncode == 0


def prove(slug, item_id, tree=None):
    import os
    p, kind, f = find_item(slug, item_id)
    if kind != "item":
        fail(f"{item_id} is a {kind}; prove is for items.")
    t = f.read_text(encoding="utf-8")
    if stage_of(t) != "build":
        fail(f"{item_id} is at {stage_of(t)}. prove runs at build.")
    plan = plan_gaps(p, t)
    if plan:
        fail(f"{item_id}: prove waits for the plan approval. {plan[0]}")
    ov = (p / "overview.md").read_text(encoding="utf-8")
    cmd, check_cmd = raw(ov, "Acceptance test command"), raw(ov, "Check command")
    if not cmd:
        fail(f"products/{slug}/overview.md has no '- Acceptance test command:' value (process/1-item.md).")
    if not check_cmd:
        fail(f"products/{slug}/overview.md has no '- Check command:' value: one command that runs all tests, lint, types and the build (process/1-item.md).")
    wt = Path(tree) if tree else item_tree(slug, f, item_id)
    if not wt.is_dir():
        fail(f"No worktree at {wt}. Run checkout, or pass the worktree path: prove {slug} {item_id} <path>")
    if git("status", "--porcelain", cwd=wt):
        fail(f"{wt} has uncommitted changes. Commit first, so the proof belongs to a commit.")
    branch = git("rev-parse", "--abbrev-ref", "HEAD", cwd=wt)
    if branch.startswith("spike/"):
        fail(f"{wt} is on a prototype's spike branch, which never proves or merges. Build {item_id} on its own branch.")
    if branch == second_build(t)[1]:
        fail(f"{wt} is on {branch}, the second build's branch, which never proves or merges. Prove the first build on its own branch.")
    bug = raw(t, "Bug fix test")
    bug = "" if re.match(r"none\b", bug.lower()) else bug
    if branch.startswith("fix/") and not bug:
        fail(f"{branch} is a fix: write the command that runs its new test on the Bug fix test line; it must fail on the commit before the fix.")
    sha = git("rev-parse", "--short=12", "HEAD", cwd=wt)
    when_ = int(git("show", "-s", "--format=%ct", "HEAD", cwd=wt))
    rows = criteria(t)
    if not rows:
        fail(f"{item_id} has no acceptance criteria.")
    need = 3 if yes_no(t, "Output comes from a model") == "yes" else 2
    proof = f.parent / f"{item_id}-proof"
    proof.mkdir(exist_ok=True)
    out, runs, failed = [], [], False
    for r in rows:
        ext = PROOF_KINDS.get(r[2].lower())
        if not ext:
            fail(f"{r[0]}: proof kind must be screenshot or output.")
        target = proof / f"{r[0]}{ext}"
        if ext == ".png" and target.exists():
            target.unlink()
        env = {**os.environ, "SPIRAL_CRITERION": r[0], "SPIRAL_PROOF_FILE": str(target), "SPIRAL_PROOF_DIR": str(proof), "SPIRAL_COMMIT": sha}
        ok, logs, note = True, [], ""
        for n in range(1, need + 1):
            res = subprocess.run(cmd, shell=True, cwd=wt, env=env, capture_output=True, text=True)
            logs.append(f"Run {n} of {need}: exit code {res.returncode}\n{res.stdout}{res.stderr}")
            dirty = git("status", "--porcelain", cwd=wt) or git("rev-parse", "--short=12", "HEAD", cwd=wt) != sha
            if res.returncode or dirty:
                ok, note = False, " (the run changed tracked files or the commit; every run must test the same commit)" if dirty and not res.returncode else ""
                break
        log = f"Criterion: {r[0]}\nText: {r[1]}\nCommit: {sha}\nCommand: {cmd}\nPasses needed in a row: {need}\n\n" + "\n".join(logs)
        if ext == ".png":
            (proof / f"{r[0]}.log").write_text(log, encoding="utf-8")
            if ok and not (target.exists() and target.stat().st_mtime >= when_ and target.read_bytes()[:8] == PNG):
                ok, note = False, " (no PNG screenshot at SPIRAL_PROOF_FILE newer than the commit)"
        else:
            target.write_text(log, encoding="utf-8")
        result = "pass" if ok else "fail"
        failed = failed or not ok
        out.append([r[0], r[1], r[2], f"{item_id}-proof/{target.name}", result, sha])
        runs.append([TODAY, sha, r[0], result])
        print(f"{r[0]} {result}{note}")
    default = field(ov, "Default branch") or "main"
    ref = default_ref(wt, default)
    mb = subprocess.run(["git", "merge-base", "HEAD", ref], cwd=wt, capture_output=True, text=True).stdout.strip() if ref else ""
    base = git("rev-parse", "--short=12", mb, cwd=wt) if mb else ""
    res = subprocess.run(check_cmd, shell=True, cwd=wt, capture_output=True, text=True)
    touched = "yes" if git("status", "--porcelain", "--untracked-files=no", cwd=wt) or git("rev-parse", "--short=12", "HEAD", cwd=wt) != sha else "no"
    (proof / "check.log").write_text(f"Commit: {sha}\nBase: {base or 'none'}\nCommand: {check_cmd}\nExit code: {res.returncode}\nChanged tracked files: {touched}\n\n"
                                     f"{res.stdout}{res.stderr}", encoding="utf-8")
    if res.returncode or touched == "yes":
        failed = True
        print(f"check command failed (exit code {res.returncode}{', and it changed tracked files' if touched == 'yes' else ''}): see {item_id}-proof/check.log")
    else:
        print("check command passed")
    was = header(proof / "bug-fix-test.log")
    if bug:
        failed = not bug_test(wt, sha, base, bug, proof / "bug-fix-test.log") or failed
    _, hits_, changed = scan_diff(wt, default)
    (proof / "secret-scan.log").write_text(f"Commit: {sha}\nDiff: {ref or 'none'}...HEAD\n\n" + ("\n".join(hits_) or "clean") + "\n", encoding="utf-8")
    scanned = ref and _ is not None
    scan = f"not run at {sha}: no {default} branch to diff against" if not scanned else f"found {len(hits_)} at {sha} (see {item_id}-proof/secret-scan.log)" if hits_ else f"clean at {sha}"
    t = f.read_text(encoding="utf-8")
    if not (was.startswith(f"Commit: {sha}\n") and f"\nCommand: {bug}\n" in was):
        t = setv(t, "Failed because of the bug", "")
    mine = {r[0]: r for r in out}
    t = put_rows(t, CRITERIA, [mine.get(r[0], r[:4] + ["", ""]) for r in criteria(t)])
    t = put_rows(t, RUNS, item_rows(t, RUNS) + runs)
    t = setv(t, "Secret scan", scan)
    blobs = {c: git("rev-parse", "--short=12", f"HEAD:{c}", cwd=wt) if git_ok(wt, "cat-file", "-e", f"HEAD:{c}") else "deleted" for c in changed}
    old = {r[0]: r for r in [(r + [""] * 4)[:4] for r in item_rows(t, CHANGED)] if r[0]}
    if changed and not has_table(t, CHANGED):
        lines = t.split("\n")
        i = next(n for n, line in enumerate(lines) if line.startswith(RUNS)) + 2
        while i < len(lines) and lines[i].startswith("|"):
            i += 1
        lines[i:i] = ["", "| Test file | Reason | Reviewer agrees (yes / no) | Version (prove writes it) |", "|-----------|--------|---------------------------|---------------------------|"]
        t = "\n".join(lines)
    if has_table(t, CHANGED):
        t = put_rows(t, CHANGED, [old[c][:3] + [blobs[c]] if c in old and old[c][3] == blobs[c] else [c, "", "", blobs[c]] for c in changed])
    f.write_text(t, encoding="utf-8")
    serious_log(f, item_id, hits(t))
    round_log(f, item_id, t)
    print(f"Secret scan: {scan}. Changed existing tests: {', '.join(changed) or 'none'}.")
    print(f"Commit {sha}. Proof in {proof.relative_to(ROOT).as_posix()}/. Next: the attack on this commit, then advance.")
    if failed or hits_ or not scanned:
        sys.exit(1)


def go_plan(p, stages, stage, off, named=None):
    """The items a go at this stage covers, each with its proved commit, and why each other waiting item is not covered.
    A person's go covers only the items it names; named None lists every waiting item, as inbox shows them."""
    here = {i: u for i, (s, u, w) in waiting_for_go(p, stages).items() if w and s == stage}
    paths = {i: path for k, i, path, s in items(p) if k == "item"}
    covered, skipped = [], []
    for i in sorted(here):
        if not off and named is not None and i not in named:
            continue
        t = paths[i].read_text(encoding="utf-8")
        sha = proved_commit(t)
        why = [] if same(safe_at(t), sha) else ["no safety check from DevOps on its commit (Safety check: safe at the proved commit, "
                                                "with rollback, backup, order and timing; who, when)"]
        if off:
            why += always_ask(p, t)
        if why:
            skipped += [(i, w) for w in why]
        else:
            covered.append((i, sha))
    return here, covered, skipped


def go(slug, person=None, *args):
    p, code = product(slug)
    owner = owner_of(p)
    off = (person or "").strip().lower() == "off"
    if not owner.strip():
        fail(f"products/{slug}/overview.md names no owner on its Owner line, so nobody can say go.")
    if not off and (person or "").strip().lower() != owner.strip().lower():
        fail(f"Only the product owner ({owner}) says go; {person} is not the product owner. Agents never deploy without it, "
             f"or without 'go {slug} off' when the product's release approval is off.")
    stages, err = release_stages(p)
    if err:
        fail(err)
    if "staging" in stages and "production" in stages and stages.index("staging") > stages.index("production"):
        fail(f"products/{slug}/overview.md: Release stages lists production before staging; staging comes before production, so the owner rewrites the line.")
    if off:
        asks = release_asks(p)
        if asks:
            fail(f"No go off for {slug}: the owner says go (inbox). Why:\n" + "\n".join(f"  - {a}" for a in asks))
    named = [a for a in args if re.fullmatch(rf"{code}-\d+", a)]
    rest = [a.lower() for a in args if a not in named]
    if off and named:
        fail("go off names no items: it covers only items that can be undone and need nothing from the owner; the owner names the others in their own go.")
    if len(rest) > 1 or (rest and rest[0] not in stages):
        fail(f"Usage: go {slug} <owner> [stage] <ID> ..., or go {slug} off [stage]; the release stages of {slug} are {', '.join(stages)}")
    if not rest and len(stages) > 1:
        fail(f"{slug} has release stages {', '.join(stages)}: name the stage (staging then production share one go; any other stage gets its own)")
    stage = rest[0] if rest else stages[0]
    here, covered, skipped = go_plan(p, stages, stage, off, named)
    for i in named:
        if i not in here:
            fail(f"{i} is not waiting for a go at {stage}: it must be at ship, with every earlier stage deployed")
    notes = [f"{i} not covered: {w}" for i, w in skipped]
    if not off and not named and here:
        paths = {i: path for k, i, path, s in items(p) if k == "item"}
        fail(f"A go by a person names its items and covers exactly those: go {slug} {owner} {stage} <ID> ... Waiting at {stage}, "
             "each with its proved commit, as the owner was shown them:\n"
             + "\n".join(f"  - {i} {proved_commit(paths[i].read_text(encoding='utf-8'))}" + ("" if here[i] == "yes" else " (can't be undone)") for i in sorted(here)))
    if not off and skipped:
        fail("No go: it covers every item it names, or none of them. Not covered:\n" + "\n".join(f"  - {n}" for n in notes))
    if not covered:
        earlier = sorted({s for s, u, w in waiting_for_go(p, stages).values() if s != stage})
        if not here and earlier:
            fail(f"{stage}: not before {', '.join(earlier)}")
        fail(f"No item waits for a go at {stage}" + (":\n" + "\n".join(f"  - {n}" for n in notes) if notes else "; items that can't be undone go only when named."))
    rows = deploy_rows(p)
    n = max((number(d["Deploy"]) for d in rows), default=0)
    goes = [stage] + (["production"] if stage == "staging" and stages[stages.index(stage) + 1:stages.index(stage) + 2] == ["production"] else [])
    by, at = ("off" if off else owner), f"{now():{WHEN}}"
    cell = ", ".join(f"{i} {c}" for i, c in covered)
    names = ", ".join(i for i in named if here[i] != "yes")
    f = p / "deploys.md"
    if not f.exists():
        shutil.copy(ROOT / "templates" / "product" / "deploys.md", f)
    t = f.read_text(encoding="utf-8")
    width = len(deploy_keys(next(line for line in t.splitlines() if line.startswith(DEPLOYS))))
    new = [[f"D{n + k + 1}", st, by, at, cell, names] + [""] * (width - 6) for k, st in enumerate(goes)]
    f.write_text(put_rows(t, DEPLOYS, item_rows(t, DEPLOYS) + new), encoding="utf-8")
    print(f"{new[0][0]}: go {'off' if off else 'by ' + owner} for {stage}: {cell}. It covers this deploy and rolling it back, nothing else.")
    if len(new) > 1:
        print(f"{new[1][0]}: production under the same go, once {new[0][0]} is deployed and every staging value is as expected.")
    for line in notes:
        print(line)
    print(f"Next: merge what can-merge allows, run can-deploy {slug} {new[0][0]} on the merged commit before deploying, "
          f"then fill Values seen (with the time read) and Result in products/{slug}/deploys.md.")


def can_deploy(slug, did=None, repo=None, live=None):
    """The merged commit holds exactly the approved items on what is live, passes the check command, and DevOps said safe for each item."""
    p, code = product(slug)
    if not did:
        fail(f"Usage: can-deploy {slug} <D#> [repo] [live commit]")
    rows = deploy_rows(p)
    d = next((r for r in rows if r["Deploy"] == did), None)
    if not d:
        fail(f"No deploy {did} in products/{slug}/deploys.md.")
    if d["Result"]:
        fail(f"{did} is closed ({d['Result']}): a new deploy needs a new go (inbox).")
    set_deploy(p, did, {"Commit": "", "Checked at": ""})

    def refuse(bad):
        set_deploy(p, did, {"Commit": "", "Checked at": ""})
        print(f"no: do not deploy {did}. Why:")
        for b in bad:
            print(f"  - {b}")
        sys.exit(1)
    why = cancelled(p, d, rows)
    if why:
        refuse([f"{did} was cancelled by {why}: its items need a new go (inbox); a go in the same minute as a rollback or incident counts as "
                "before it, so record the go again"])
    repo = Path(repo) if repo else work_root() / "repos" / slug
    if not repo.is_dir() or not git_ok(repo, "rev-parse", "--git-dir"):
        refuse([f"No git clone at {repo}: pass the clone that holds the merged commit: can-deploy {slug} {did} <repo>"])
    if git("status", "--porcelain", cwd=repo):
        refuse([f"{repo} has uncommitted changes: deploy only a committed, merged commit."])
    head = git("rev-parse", "--short=12", "HEAD", cwd=repo)
    stages, err = release_stages(p)
    ov = (p / "overview.md").read_text(encoding="utf-8")
    base_name = field(ov, "Default branch") or "main"
    paths = {i: path for k, i, path, s in items(p) if k == "item"}
    texts = {i: paths[i].read_text(encoding="utf-8") if i in paths else "" for i in d["items"]}
    bad = [] if d["items"] else [f"{did}: the go names no items, and a release carries exactly the approved items"]
    main = default_ref(repo, base_name)
    if not main or not git_ok(repo, "merge-base", "--is-ancestor", "HEAD", main):
        bad.append(f"{head} is not on {base_name}: deploy only a commit merged to {base_name}")
    by, owner = d.get("Go by", "").strip().lower(), owner_of(p).strip().lower()
    if by != "off" and (not owner or by != owner):
        bad.append(f"{did}: go by {d.get('Go by') or 'nobody'}, who is not the product owner ({owner_of(p)}); only the owner's go counts")
    for i in sorted(d["items"]):
        t = texts.get(i, "")
        if by == "off":
            bad += [f"{i}: {w}, so the owner says go for it; go off never covers it" for w in always_ask(p, t)]
        else:
            if yes_no(t, "Can be undone") != "yes" and i not in d["named"]:
                bad.append(f"{i} can't be undone and is not named in {did}")
            open_ = round_state(p, t)[2]
            bad += [f"{i}: a serious hit is open ({', '.join(open_)}): it deploys once fixed, or accepted by the owner after round 2"] if open_ else []
            bad += [f"{i}: an owner question is open"] if open_questions(t) else []
        if not same(proved_commit(t), d["commits"].get(i, "")):
            bad.append(f"{i}: {did} covered it at {d['commits'].get(i) or 'no commit'}, but its proved commit is now {proved_commit(t) or 'none'}: it needs a new go")
    k, e = stages.index(d["Stage"]) if d["Stage"] in stages else 0, partner(rows, d, stages)
    before = {i: e for i in d["items"]} if e else {}
    for i in sorted(d["items"]) if k and not e else []:
        mine = [r for r in item_deploys(p, i, texts.get(i, ""), rows) if r["Stage"] == stages[k - 1]]
        before.update({i: mine[-1]} if mine else {})
        if not mine or not stage_done(p, mine[-1], texts.get(i, "")):
            bad.append(f"{i}: {stages[k - 1]} is not done ({mine[-1]['Deploy'] if mine else 'no deploy yet'}): {d['Stage']} waits until it is deployed, "
                       "read after its check and every value is as expected")
    if e and not all(stage_done(p, e, texts.get(i, "")) for i in e["items"]):
        bad.append(f"{e['Deploy']} (staging) is not complete: production waits until it is deployed and every staging value is as expected")
    if d["Stage"] == "production" and "staging" in stages:
        passed = [r for r in rows if r["Stage"] == "staging" and first_word(r["Result"]) == "ok" and d["items"] <= r["items"] and r.get("Commit")]
        if not passed and not e:
            bad.append("production: these items have no staging deploy yet")
        elif passed and not same(passed[-1]["Commit"], head):
            bad.append(f"production gets the build that passed staging ({passed[-1]['Deploy']}, {passed[-1]['Commit']}), not {head}")
    prev = sorted((r for r in rows if r["Stage"] == d["Stage"] and first_word(r["Result"]) == "ok" and r.get("Commit") and r["Deploy"] != did),
                  key=lambda r: (parse_when(r.get("Checked at")) or datetime.datetime.min, number(r["Deploy"])))
    if prev:
        given = git("rev-parse", "--short=12", f"{live}^{{commit}}", cwd=repo) if live and git_ok(repo, "cat-file", "-e", f"{live}^{{commit}}") else live
        if live and not same(given, prev[-1]["Commit"]):
            bad.append(f"the live commit at {d['Stage']} is {prev[-1]['Commit']}, from {prev[-1]['Deploy']}, the last deploy there, not {live}")
        live = prev[-1]["Commit"]
    elif not live:
        refuse(bad + [f"no earlier deploy at {d['Stage']} to compare with: pass the commit live there now: can-deploy {slug} {did} {repo} <live commit>"])
    if not git_ok(repo, "cat-file", "-e", f"{live}^{{commit}}"):
        refuse(bad + [f"the live commit {live} is not in {repo}: fetch it, or pass the commit live at {d['Stage']}"])
    plan = []
    for i in sorted(d["items"]):
        c, t = d["commits"].get(i, ""), texts.get(i, "")
        log = paths[i].parent / f"{i}-proof" / "check.log" if i in paths else None
        logged = log.read_text(encoding="utf-8", errors="replace") if log and log.is_file() else ""
        base = re.search(r"^Base: ([0-9a-f]{7,40})$", logged, re.M)
        if not c:
            bad.append(f"{i}: the go names no commit for it")
        elif not git_ok(repo, "cat-file", "-e", f"{c}^{{commit}}"):
            bad.append(f"{i}: commit {c} is not in {repo}: fetch its branch")
        elif not (same(re.search(r"^Commit: (\S+)", logged).group(1) if logged.startswith("Commit: ") else "", c) and base):
            bad.append(f"{i}: its check log has no base for {c}: run prove again")
        else:
            plan.append((i, base.group(1), c))
        if not same(safe_at(t), c):
            bad.append(f"{i}: DevOps has not said safe at {c or 'its commit'} (Safety check)")
    one, sha = set(d["commits"].values()), safe_in(d.get("Safe at the merged commit", ""))
    pr = len(one) == 1 and raw(ov, "Merging deploys by itself").strip().rstrip(".").lower() == "yes" and same(sha, min(one))
    if len(d["items"]) > 1 and not (same(sha, head) or pr):
        bad.append(f"{did} carries {len(d['items'])} items: DevOps judges them together and writes safe at the merged commit {head} in the row's "
                   "'Safe at the merged commit' cell (rollback, backup, order and timing; who, when); where merging deploys by itself and one PR "
                   "carries them all, safe at the PR's head commit before the merge")

    def merged(base, ours, theirs):
        r = subprocess.run(["git", "merge-tree", "--write-tree", f"--merge-base={base}", ours, theirs], cwd=repo, capture_output=True, text=True)
        return r.stdout.split()[0] if r.returncode == 0 and r.stdout.split() else ""
    held = [i for i, b, c in plan if merged(b, live, c) == git("rev-parse", f"{live}^{{tree}}", cwd=repo)]
    if held:
        bad.append(f"the live commit {live} already holds {', '.join(held)}: pass the commit live at {d['Stage']} now, from before these items")
    if plan and len(plan) == len(d["items"]) and not held:
        acc = git("rev-parse", f"{live}^{{commit}}", cwd=repo)
        for i, b, c in plan:
            tree = merged(b, acc, c)
            if not tree:
                bad.append(f"{i} does not merge cleanly onto {live}")
                break
            acc = git("-c", "user.name=spiral", "-c", "user.email=spiral@localhost", "commit-tree", tree, "-p", acc, "-m", f"can-deploy {did}: {i}", cwd=repo)
        else:
            if git("rev-parse", f"{acc}^{{tree}}", cwd=repo) != git("rev-parse", "HEAD^{tree}", cwd=repo):
                files = git("diff", "--name-only", acc, "HEAD", cwd=repo).split()
                bad.append(f"{head} differs from the approved items on {live}: it holds changes from outside the approved items, or misses some of theirs "
                           f"({', '.join(files[:5])}); a release carries exactly the approved items")
    cmd = raw(ov, "Check command")
    if not cmd:
        bad.append("no Check command in the overview")
    else:
        res = subprocess.run(cmd, shell=True, cwd=repo, capture_output=True, text=True)
        if res.returncode:
            bad.append(f"the check command failed on {head} (exit code {res.returncode}): {(res.stdout + res.stderr).strip()[-300:]}")
        if git("status", "--porcelain", "--untracked-files=no", cwd=repo):
            bad.append(f"the check command changed tracked files in {repo}: a check only reads; reset them and fix the check")
        after = git("rev-parse", "--short=12", "HEAD", cwd=repo)
        if after != head:
            bad.append(f"the check command switched {repo} from {head} to {after}: a check only reads; switch back and fix the check")
    if bad:
        refuse(bad)
    set_deploy(p, did, {"Commit": head, "Checked at": f"{now():{WHEN}}"})
    for i in sorted(set(d["items"]) & set(paths)):
        paths[i].write_text(stage_copy(texts[i], before.get(i)), encoding="utf-8")
    print(f"yes: deploy {head} for {did} ({d['Stage']}): it holds exactly {', '.join(sorted(d['items']))} on {live} and passes the check command. "
          f"Then fill Values seen, what was read with the time, and Result in products/{slug}/deploys.md, and each item's values as read at {d['Stage']}.")


def lessons_missing(p):
    """A rollback or incident whose failing case is not a test or eval case yet blocks agent merges in the product."""
    bad, rolled = [], {}
    for d in deploy_rows(p):
        if first_word(d["Result"]).startswith("roll"):
            for i in d["items"]:
                rolled.setdefault(i, set()).add(d["Deploy"])
    for kind, i, path, s in items(p):
        if kind == "item":
            t = path.read_text(encoding="utf-8")
            done = set(re.findall(r"D\d+", raw(t, "Rolled back in")))
            gone = rolled.get(i, set()) | done
            if gone and (not gone <= done or first_word(raw(t, "Lesson")) in NOT_DONE):
                bad.append(f"{i} was rolled back in {', '.join(sorted(gone))}: its failing case is not a test or eval case yet (advance it, then its Lesson line)")
        if kind == "incident":
            t = path.read_text(encoding="utf-8")
            if first_word(raw(t, "Reproduced")) in NOT_DONE and first_word(raw(t, "Case added to the eval set")) in NOT_DONE:
                bad.append(f"{i}: the incident's failing case is not a test or eval case yet (Reproduced, or Case added to the eval set)")
        if kind == "cycle" and (path / "release.md").exists():
            out = field((path / "release.md").read_text(encoding="utf-8"), "Released to everyone")
            if first_word(out).startswith("roll") and not re.search(r"[A-Z]+-INC-\d+", out):
                bad.append(f"{i}: its release was rolled back with no incident named, so its failing case is not on record")
    return bad


def repo_url(p):
    """The first URL on the overview's Repo URL line as https://host/owner/repo, lower case, or ''."""
    v = raw((p / "overview.md").read_text(encoding="utf-8"), "Repo URL").strip()
    m = re.match(r"(?:https?://|git@)([\w.-]+)[/:]([\w.-]+)/([\w.-]+?)(?:\.git)?/?(?=[\s,;)]|$)", v)
    return f"https://{m.group(1)}/{m.group(2)}/{m.group(3)}".lower() if m else ""


def ci_gaps(p, t):
    """Green CI on the item's pull request in the product's repo, with the proved commit at its head, read with gh (or $SPIRAL_GH)."""
    import os
    pr, gh, url = raw(t, "Pull request"), os.environ.get("SPIRAL_GH") or "gh", repo_url(p)
    if not re.fullmatch(r"https://[\w.-]+/[\w.-]+/[\w.-]+/pull/\d+", pr):
        return ["Pull request: the item's PR link, so can-merge can read its CI"]
    if not url:
        return [f"products/{p.name}/overview.md: Repo URL is not set, so can-merge can't tell the PR is the product's"]
    if not pr.lower().startswith(url + "/pull/"):
        return [f"Pull request {pr} is not in the product's repo ({url}, its Repo URL)"]
    def at():
        h = subprocess.run(f"{gh} pr view {pr} --json headRefOid --jq .headRefOid", shell=True, capture_output=True, text=True)
        return h.stdout.strip() if not h.returncode else ""
    first, proved = at(), proved_commit(t)
    r = subprocess.run(f"{gh} pr checks {pr}", shell=True, capture_output=True, text=True)
    bad = [f"CI on {pr} is not green (gh pr checks exit code {r.returncode}): an agent merges only on green CI"] if r.returncode else []
    for h in dict.fromkeys((first, at())):
        if not same(h, proved):
            bad.append(f"the head of {pr} is {h or 'unknown'}, not the proved commit {proved or '(none)'}, before or after its checks were read: "
                       "push the proved commit, or prove the PR's head")
    return bad


def can_merge(slug, item_id, tree=None):
    p, kind, f = find_item(slug, item_id)
    if kind != "item":
        fail(f"{item_id} is a {kind}; can-merge is for items (process/1-item.md, Who merges).")
    t = f.read_text(encoding="utf-8")
    if stage_of(t) != "ship":
        fail(f"{item_id} is at {stage_of(t)}; can-merge is for an item at ship, after every build check passed.")
    bad = build_gaps(p, f, t, tree)
    ov = (p / "overview.md").read_text(encoding="utf-8")
    rel = f"products/{slug}/overview.md"
    for label in ("Agents merge", "Merging deploys by itself"):
        if len(re.findall(rf"^- {label}\b", ov, re.M)) > 1:
            bad.append(f"{rel}: more than one '{label}' line, which is unclear, so a person merges")
    if raw(ov, "Agents merge").strip().rstrip(".").lower() != "yes":
        bad.append(f"{rel}: 'Agents merge' is {raw(ov, 'Agents merge') or 'not set'}, so a person merges")
    if raw(ov, "Merging deploys by itself").strip().rstrip(".").lower() != "no":
        bad.append(f"{rel}: 'Merging deploys by itself' is {raw(ov, 'Merging deploys by itself') or 'not set'}; an agent merges only where merging does not deploy")
    for n, line in enumerate(ov.splitlines(), 1):
        if re.search(r"\bmerg", line, re.I) and not re.match(r"- (Agents merge|Merging deploys by itself)\b", line):
            bad.append(f"{rel}:{n}: names merging; the stricter product rule wins, so a person merges until the owner rewrites the line")
    for label in ("Acceptance test command", "Check command"):
        if not raw(ov, label):
            bad.append(f"{rel}: '{label}' is not set")
    if yes_no(t, "Can be undone") != "yes":
        owner = owner_of(p).strip().lower()
        mine = item_deploys(p, item_id, t)
        last = mine[-1] if mine else {}
        if not (last and item_id in last["named"] and item_id in last["items"] and not last["Result"] and last.get("Go at")
                and owner and last.get("Go by", "").strip().lower() == owner and same(last["commits"].get(item_id, ""), proved_commit(t))):
            bad.append(f"{item_id} can't be undone: the owner must name it in a go first, on its proved commit {proved_commit(t) or '(none)'}, "
                       f"and until then it stays an open PR (go {slug} <owner> {item_id})")
    bad += ci_gaps(p, t) + lessons_missing(p)
    if bad:
        print(f"no: a person merges {item_id}. Why:")
        for b in bad:
            print(f"  - {b}")
        sys.exit(1)
    print(f"yes: agents may merge {item_id}. Merge it, then deploy only under the release approval, after can-deploy says yes.")


def stop(slug, item_id, who=None, *why):
    p, kind, path = find_item(slug, item_id)
    if kind == "item":
        main, allowed, after = path, ("design", "build"), "a deploy that went wrong takes its rollback under its go (process/1-item.md, Ship)"
    elif kind == "cycle":
        main, allowed, after = path / "cycle.md", tuple(CYCLE_STAGES[:5]), f"a release that went wrong takes its rollback ({OLD}/process/9-release-watch.md)"
    else:
        fail(f"{item_id} is a {kind}; stop is for items and 5.x cycles. A prototype is dropped (Decision drop, process/0-prototype.md).")
    if not (who or "").strip() or not " ".join(why).strip():
        fail(f"stop needs who and why: stop {slug} {item_id} <who> <why>")
    t = main.read_text(encoding="utf-8")
    cur = stage_of(t)
    if cur == "stopped":
        fail(f"{item_id} is already stopped.")
    if cur not in allowed:
        fail(f"{item_id} is at {cur}; stop works at {', '.join(allowed)}. Instead, {after}.")
    t = re.sub(r"^- Stage: \w+", lambda m: f"- Stage: stopped\n- Stopped by: {who}, {TODAY}\n- Stopped because: {' '.join(why)}", t, count=1, flags=re.M)
    main.write_text(t, encoding="utf-8")
    print(f"{item_id}: {cur} -> stopped")


def brief(role=None, slug=None, ref=None, second=None):
    """A role's rules from process/agents.md and the facts it needs, with full paths. The attacker's brief holds no Maker notes and no item path;
    the second Maker's holds nothing of the first build."""
    if role not in ROLES or (second and second != "second") or (second and role != "maker"):
        fail("Usage: brief bridge | scout | maker | attacker | devops [slug] [ID, or D# for devops] [second, for the second Maker]")
    text = (ROOT / "process" / "agents.md").read_text(encoding="utf-8")
    title = "DevOps" if role == "devops" else role.title()
    m = re.search(rf"^### {title}\b.*?(?=^#{{2,3}} |\Z)", text, re.M | re.S)
    out = [m.group().rstrip() if m else f"### {title}\n(process/agents.md has no section for this role yet)", "", "## Facts"]
    if role != "attacker":
        out.append(f"- Workspace: {ROOT} (commands: python3 -I {ROOT / 'tools' / 'spiral.py'} <command>)")
    if slug:
        p, code = product(slug)
        ov = (p / "overview.md").read_text(encoding="utf-8")
        if role != "attacker":
            out += [f"- Product overview: {p / 'overview.md'}", f"- Deploys: {p / 'deploys.md'}"]
        if ref and role == "devops" and re.fullmatch(r"D\d+", ref):
            out += devops_facts(p, slug, ref)
        elif ref:
            p, kind, f = find_item(slug, ref)
            if kind != "item":
                fail(f"{ref} is a {kind}; brief takes an item ID (or a D# for devops).")
            t = f.read_text(encoding="utf-8")
            if role == "attacker":
                out += attacker_facts(p, slug, ref, f, t, ov)
            elif second:
                out += second_facts(p, slug, ref, f, t)
            else:
                wt = item_tree(slug, f, ref)
                br = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=wt, capture_output=True, text=True).stdout.strip() if wt.is_dir() else ""
                out += [f"- Item: {ref} at {stage_of(t)}: {f}", f"- Proof folder: {f.parent / f'{ref}-proof'}",
                        f"- Worktree: {wt}" + (f" (branch {br})" if br else " (not made yet: checkout, or the Orca worktree)")]
                if role == "maker" and two_builds(t):
                    out.append("- Two builds: you are the first Maker. The second Maker builds blind from the same plan; your branch goes on, theirs never merges.")
    print("\n".join(out))


def plan_facts(t):
    """What both Makers and the attacker get: the request, the plan, the owner's answers, the criteria, the values and the reference."""
    out = [f"- Request: {raw(t, 'Request')}", f"- Sharpened request and plan: {raw(t, 'Sharpened request')}",
           f"- Reference to compare with: {raw(t, 'Reference to compare with')}", f"- Can be undone: {raw(t, 'Can be undone')}"]
    out += [f"- Owner answer: {r[0]} {r[1]}" for r in item_rows(t, QUESTIONS) if len(r) > 1 and r[0]]
    out += [f"- Criterion {r[0]} ({r[2]}): {r[1]}" for r in criteria(t)]
    out += [f"- Expected value: {r[0]}, read in {r[1]}, expected {r[2]}" for r in [(r + [""] * 5)[:5] for r in item_rows(t, VALUES)] if r[0]]
    return out


def second_facts(p, slug, iid, f, t):
    wt = item_tree(slug, f, iid)
    first = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=wt, capture_output=True, text=True).stdout.strip() if wt.is_dir() else ""
    branch = second_build(t)[1] or (f"{first}-second" if first and first != "HEAD" else f"feat/{iid}-{item_name(f)}-second")
    base = field((p / "overview.md").read_text(encoding="utf-8"), "Default branch") or "main"
    return [f"- Item: {iid} {item_name(f)}", f"- Your branch: {branch}, from {base}, in your own clone; it never merges"] + plan_facts(t) + [
        "- When both builds are done, give Bridge your branch and commit for the Second build line. You see the first build only after that."]


def attacker_facts(p, slug, iid, f, t, ov):
    wt = item_tree(slug, f, iid)
    branch = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=wt, capture_output=True, text=True).stdout.strip() if wt.is_dir() else ""
    rnd = number(raw(t, "Round"))
    reviewed = [r for r in item_rows(t, REVIEWERS) if r and r[0]]
    out = [f"- Item: {iid} {item_name(f)}", f"- Repo: {raw(ov, 'Repo URL') or '(not set in the overview: ask Bridge)'}",
           f"- Branch: {branch or '(ask Bridge)'}", f"- Commit to review: {proved_commit(t) or '(not proved yet)'}",
           f"- Round: {rnd + 1 if reviewed else max(rnd, 1)}"] + plan_facts(t)
    out.append("- List your own cases before you open the diff or the Maker's tests, and say where they are (Cases listed before the diff). "
               "Each hit comes with a failing test, and you mark each serious or minor (process/1-item.md, Attack).")
    if first_word(field(ov, "Has a UI")) == "yes":
        out.append("- Has a UI: run it; at phone width (390 px) and full width, try the main task, wrong input, back and refresh; compare with the reference full size and cropped.")
    if yes_no(t, "Output comes from a model") == "yes":
        out.append("- Output comes from a model: check the eval set version and its threshold, run the earlier cases, keep pinned versions, and zero safety failures.")
    log = f.parent / f"{iid}-proof" / "bug-fix-test.log"
    if log.is_file():
        text = log.read_text(encoding="utf-8", errors="replace")
        base = re.search(r"^Commit before the fix: (\S+)", text, re.M)
        code = re.search(r"^Exit code before the fix: (.+)$", text, re.M)
        before = text.split("--- before the fix ---\n", 1)[-1].split("\n--- at the fix ---", 1)[0]
        cmd = raw(t, "Bug fix test")
        for x in sorted({v for q in (f, f.parent, wt, ROOT, work_root()) for v in (str(q), q.as_posix(), str(q).replace("\\", "\\\\"))} | {f.name, f.stem},
                        key=len, reverse=True):
            before, cmd = (re.sub(re.escape(x), "<path>", s, flags=re.I) for s in (before, cmd))
        out.append(f"- Bug fix test: {cmd}. On the commit before the fix ({base.group(1) if base else '?'}) it exited "
                   f"{code.group(1) if code else '?'} with this output:\n```\n{before.strip()[-2000:]}\n```\n"
                   "  Confirm it failed because of the bug, not an import or a crash (Failed because of the bug).")
    return out


def devops_facts(p, slug, did):
    rows = deploy_rows(p)
    d = next((r for r in rows if r["Deploy"] == did), None)
    if not d:
        fail(f"No deploy {did} in products/{slug}/deploys.md.")
    paths = {i: path for k, i, path, s in items(p) if k == "item"}
    out = [f"- Deploy {did}: {d['Stage']}, go {d.get('Go by')} at {d.get('Go at')}; Commit {d.get('Commit') or '(can-deploy writes it)'}, "
           f"Checked at {d.get('Checked at') or '(not yet)'}, Result {d['Result'] or '(open)'}", f"- Items: {d.get('Items')}"]
    for i in sorted(d["items"]):
        t = paths[i].read_text(encoding="utf-8") if i in paths else ""
        out.append(f"  - {i}: {paths.get(i, '(no item file)')}; can be undone {raw(t, 'Can be undone')}; schema changes {raw(t, 'Schema changes')}; "
                   f"rollback tried: {raw(t, 'Rollback tried')}; safety check: {raw(t, 'Safety check') or '(not yet)'}")
    if len(d["items"]) > 1:
        out.append(f"- Two or more items: judge them together at the merged commit and write safe or not safe at it in the row's 'Safe at the merged commit' "
                   f"cell, with rollback, backup, order and timing; who, when. Now: {d.get('Safe at the merged commit') or '(empty)'}")
    out.append(f"- Before deploying: python3 -I {ROOT / 'tools' / 'spiral.py'} can-deploy {slug} {did} [repo] [live commit]. "
               "After it: Values seen, what was read with the time, each item's values as read at this stage, then Result "
               "(ok, rolled back with the time, or not deployed).")
    return out


# Prototypes (process/0-prototype.md). The owner's choices for the stage live here, one place each.

PROTOTYPE_TIME_BOX_DAYS = 1
PROTOTYPE_ENTRY = {
    "feature": "A new feature or a change to one, not a bug fix or a wording change",
    "clear-goal": "The goal is clear: who it is for and what it should let them do",
    "no-money": "Touches no money, payments or billing",
    "no-personal-data": "Touches no personal data, including anything tied to a named customer or account, such as their orders",
    "no-security": "Touches no security setting",
}
PROTOTYPE_KEEP_BY = "owner"
PROTOTYPE_STAGES = ["prototype", "tryout", "accepted", "dropped"]
PROTOTYPE_GUARDS = ["Runs only in the sandbox or preview location", "Fake or copied data only"]
NOT_SANDBOX = re.compile(r"\b(prod|production|live|release|released)\b", re.I)
REAL_DATA = re.compile(r"\b(prod|production|live)\b|\breal (customer|user|payment|personal)", re.I)
DENIED = re.compile(r"\b(no|not|never|without)( any)? (real|production|prod|live)\b", re.I)
WHEN = "%Y-%m-%d %H:%M"


def now():
    return datetime.datetime.now(TZ).replace(second=0, microsecond=0, tzinfo=None)


def parse_when(text):
    try:
        return datetime.datetime.strptime((text or "").strip(), WHEN)
    except ValueError:
        return None


def add_working_days(start, days):
    end = start
    while days:
        end += datetime.timedelta(days=1)
        if end.weekday() < 5:
            days -= 1
    return end


def time_box_end(t):
    if field(t, "Extension granted by"):
        return parse_when(field(t, "Extension new end"))
    return parse_when(field(t, "Time box end"))


def prototype_name(f):
    return re.match(r"\d{4}-\d\d-\d\d-[A-Z]+-P-\d+-(.+)\.md$", f.name).group(1)


def keep_gap(p, name):
    owner = owner_of(p)
    if not name:
        return "Decided by: the name of the person who kept it"
    if PROTOTYPE_KEEP_BY == "owner" and name.strip().lower() != owner.strip().lower():
        return f"Decided by is {name}: only the product owner ({owner}) can keep a prototype"
    return ""


def new_prototype(slug, name, *words):
    p, code = product(slug)
    short(name)
    missing = [w for w in PROTOTYPE_ENTRY if w not in words]
    unknown = [w for w in words if w not in PROTOTYPE_ENTRY]
    if missing or unknown:
        lines = [f"  - {w}: {PROTOTYPE_ENTRY[w]}" for w in missing] + [f"  - {w}: not an entry check word" for w in unknown]
        fail("Not prototype first: start as an item instead (new-item, process/1-item.md). Each word confirms one line of the entry check; "
             "missing or unknown:\n" + "\n".join(lines) + f"\nWhen every line is true: new-prototype {slug} {name} " + " ".join(PROTOTYPE_ENTRY))
    d = p / "prototypes"
    d.mkdir(exist_ok=True)
    n = next_number(d, rf"{code}-P-(\d+)")
    pid = f"{code}-P-{n:03d}"
    f = d / f"{TODAY}-{pid}-{name}.md"
    start = now()
    end = add_working_days(start, PROTOTYPE_TIME_BOX_DAYS)
    s = stamp((ROOT / "templates" / "prototype.md").read_text(encoding="utf-8")).replace("<short title>", f"{pid} {name}")
    s = s.replace("- Date:", f"- Date: {TODAY}", 1).replace("- Owner:", f"- Owner: {owner_of(p)}", 1)
    s = s.replace("the request starts as an item instead.\n", "the request starts as an item instead.\n" + "".join(f"- [x] {line}\n" for line in PROTOTYPE_ENTRY.values()), 1)
    s = s.replace("- Time box start:", f"- Time box start: {start:{WHEN}}", 1).replace("- Time box end:", f"- Time box end: {end:{WHEN}}", 1)
    f.write_text(s, encoding="utf-8")
    print(f"Created {f.relative_to(ROOT).as_posix()}. Time box ends {end:{WHEN}}. Copy the request in word for word, build it in a sandbox "
          f"or on a preview branch spike/{pid}-{name} with fake or copied data, fill the guards, then advance it to tryout.")


def prototype_gate(p, item_id, t):
    bad = [f"entry check not ticked: {line} (if it is not true, the request starts as an item)" for line in PROTOTYPE_ENTRY.values() if not ticked(t, line)]
    bad += [f"guards: tick '{g}'" for g in PROTOTYPE_GUARDS if not ticked(t, g)]
    if not raw(t, "Request"):
        bad.append("Request: copy the request in word for word")
    loc = raw(t, "Sandbox or preview location")
    base = field((p / "overview.md").read_text(encoding="utf-8"), "Default branch") or "main"
    if not loc:
        bad.append("Sandbox or preview location: where a person can try it (a sandbox, or a preview branch)")
    elif NOT_SANDBOX.search(" ".join(w for w in loc.split() if item_id not in w)):
        bad.append(f"Sandbox or preview location '{loc}': a prototype never deploys to production or releases; use a sandbox or a preview branch")
    elif {base, f"origin/{base}"} & {w.strip(",.;") for w in loc.split()}:
        bad.append(f"Sandbox or preview location '{loc}' is the default branch {base}; use a preview branch")
    data = raw(t, "Data used")
    if first_word(data) not in ("fake", "copied"):
        bad.append("Data used: fake or copied data only, then where it came from")
    elif REAL_DATA.search(DENIED.sub("", data)):
        bad.append(f"Data used '{data}': never a production database or real customer data")
    end = time_box_end(t)
    if not end:
        bad.append("Time box end: missing or not YYYY-MM-DD HH:MM")
    elif now() > end:
        bad.append(f"the time box ran out at {end:{WHEN}}: back to the owner, who drops it (Decision drop, with a reason) or grants one more time box with extend")
    return bad


def advance_prototype(p, item_id, f):
    t = f.read_text(encoding="utf-8")
    cur = stage_of(t)
    if cur not in PROTOTYPE_STAGES:
        fail(f"{f.relative_to(ROOT).as_posix()} has no valid '- Stage:' line ({', '.join(PROTOTYPE_STAGES)}).")
    if cur == "accepted":
        if field(t, "Intake opened on keep") and not field(t, "Item opened on keep"):
            fail(f"{item_id} is already accepted: the work goes on from 5.x intake {field(t, 'Intake opened on keep')}, as an item whose From line names it. Nothing moves from a prototype to build, a merge or a deploy.")
        fail(f"{item_id} is already accepted: the work goes on in item {field(t, 'Item opened on keep')}, from design. Nothing moves from a prototype to build, a merge or a deploy.")
    if cur == "dropped":
        fail(f"{item_id} is already dropped.")
    decision, by = first_word(field(t, "Decision")), field(t, "Decided by")
    bad = []
    if decision == "drop":
        nxt = "dropped"
        bad += [] if by else ["Decided by: the name of the person who dropped it"]
        bad += [] if raw(t, "Drop reason") else ["Drop reason: one line on why"]
    elif cur == "prototype":
        nxt = "tryout"
        bad += [f"Decision is '{decision}': before the tryout only drop applies"] if decision else []
        bad += prototype_gate(p, item_id, t)
    else:
        nxt = "accepted" if decision == "keep" else "prototype"
        if decision not in ("keep", "change"):
            bad.append("Decision: a person tries the prototype and writes keep, change or drop")
        bad += [] if raw(t, "Tryout notes") else ["Tryout notes: what the person saw when they tried it"]
        if decision == "keep":
            bad += [g for g in [keep_gap(p, by)] if g]
        elif decision == "change" and not by:
            bad.append("Decided by: who asked for the change")
    if bad:
        print(f"{item_id} stays at {cur}. Missing:")
        for b in bad:
            print(f"  - {b}")
        sys.exit(1)
    notes = (raw(t, "Drop reason") if nxt == "dropped" else raw(t, "Tryout notes")).replace("|", "/")
    t = put_rows(t, "| Date | Decision | Decided by", table_rows(t, "### Decisions") + [[TODAY, decision or "tryout", by, notes]]) if cur == "tryout" or nxt == "dropped" else t
    t = re.sub(r"^- Stage: \w+", f"- Stage: {nxt}", t, count=1, flags=re.M)
    if nxt == "prototype":
        t = re.sub(r"^(- Decision \(keep, change or drop\):).*$", r"\1", t, count=1, flags=re.M)
        t = re.sub(r"^(- Decided by \(only the product owner can keep\):).*$", r"\1", t, count=1, flags=re.M)
    if nxt == "accepted":
        _, code = product(p.name)
        path, iid = make_item(p, code, prototype_name(f), {"From": f"{raw(t, 'From')}; prototype {item_id}", "Request": raw(t, "Request"),
                                                           "Sharpened request": f"Tryout notes from {item_id}: {raw(t, 'Tryout notes')}"})
        t = setv(t, "Item opened on keep", iid) if "- Item opened on keep" in t else re.sub(r"^- Intake opened on keep:.*$", f"- Item opened on keep: {iid}", t, count=1, flags=re.M)
    f.write_text(t, encoding="utf-8")
    print(f"{item_id}: {cur} -> {nxt}")
    if nxt == "accepted":
        print(f"Opened item {iid} at design: {path.relative_to(ROOT).as_posix()}. Next: design (process/1-item.md), with the tryout notes as evidence.")


def extend(slug, item_id, who):
    p, kind, f = find_item(slug, item_id)
    if kind != "prototype":
        fail(f"{item_id} is a {kind}; extend is for prototypes.")
    t = f.read_text(encoding="utf-8")
    if stage_of(t) != "prototype":
        fail(f"{item_id} is at {stage_of(t)}; only a prototype at the prototype stage gets more time.")
    owner = owner_of(p)
    if who.strip().lower() != owner.strip().lower():
        fail(f"Only the product owner ({owner}) grants one more time box; {who} is not the product owner.")
    if field(t, "Extension granted by"):
        fail(f"{item_id} already had its one extension, granted by {field(t, 'Extension granted by')}. The owner drops it (Decision drop, with a reason).")
    end = add_working_days(now(), PROTOTYPE_TIME_BOX_DAYS)
    t = re.sub(r"^(- Extension granted by[^:\n]*:).*$", lambda m: f"{m.group(1)} {owner}", t, count=1, flags=re.M)
    t = re.sub(r"^(- Extension new end[^:\n]*:).*$", lambda m: f"{m.group(1)} {end:{WHEN}}", t, count=1, flags=re.M)
    f.write_text(t, encoding="utf-8")
    print(f"{item_id}: one more time box granted by {owner}, extended to {end:{WHEN}}.")


def prototype_errors():
    bad = []
    for f in ROOT.glob("products/*/prototypes/*.md"):
        t, rel = f.read_text(encoding="utf-8"), f.relative_to(ROOT).as_posix()
        s = stage_of(t)
        if s not in PROTOTYPE_STAGES:
            bad.append(f"{rel}: '- Stage:' must be one of {', '.join(PROTOTYPE_STAGES)}")
            continue
        if s in ("prototype", "tryout"):
            bad += [f"{rel}: entry check not ticked: {line}; the request starts as an item" for line in PROTOTYPE_ENTRY.values() if not ticked(t, line)]
        end = time_box_end(t)
        if s == "prototype" and not end:
            bad.append(f"{rel}: time box end missing or unreadable")
        elif s == "prototype" and now() > end:
            bad.append(f"{rel}: past its time box (ended {end:{WHEN}}); the owner drops it or grants one more time box with extend")
    return bad + merged_prototypes()


def merged_prototypes():
    """Prototype branches merged to the default branch, as far as the local clone in <work>/repos/<slug> shows (no fetch)."""
    bad = []
    for p in sorted((ROOT / "products").iterdir()) if (ROOT / "products").exists() else []:
        repo = work_root() / "repos" / p.name
        if not (p / "overview.md").exists() or not (repo / ".git").exists():
            continue
        ids = [i for k, i, path, s in items(p) if k == "prototype"]
        base = field((p / "overview.md").read_text(encoding="utf-8"), "Default branch") or "main"
        ref = next((r for r in (f"origin/{base}", base) if subprocess.run(["git", "rev-parse", "--verify", "-q", f"{r}^{{commit}}"], cwd=repo, capture_output=True).returncode == 0), None)
        if not ids or not ref:
            continue
        out = lambda *a: subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True).stdout.split("\n")
        mainline = set(out("rev-list", "--first-parent", ref))
        subjects = out("log", ref, "--format=%s")
        refs = [r for r in out("for-each-ref", "--format=%(refname:short) %(objectname)", "refs/heads", "refs/remotes") if r]
        for i in ids:
            pat = re.compile(rf"(?<![A-Za-z0-9-]){re.escape(i)}(?!\d)")
            hits = [f"commit '{s}'" for s in subjects if pat.search(s) and (f"spike/{i}" in s or s.lower().startswith("spike"))]
            for r in refs:
                name, sha = r.rsplit(" ", 1)
                if pat.search(name) and sha not in mainline and subprocess.run(["git", "merge-base", "--is-ancestor", sha, ref], cwd=repo).returncode == 0:
                    hits.append(f"branch {name}")
            if hits:
                bad.append(f"products/{p.name}: prototype {i} merged to {base} in {repo} ({hits[0]}); prototype code never merges, an item rebuilds it or covers it with tests")
    return bad


def advance(slug, item_id, tree=None):
    p, kind, path = find_item(slug, item_id)
    if kind == "item":
        return advance_item(p, item_id, path, tree)
    if kind == "cycle":
        main, stages, check_fn = path / "cycle.md", CYCLE_STAGES, cycle_gate
    elif kind == "fast lane":
        main, stages, check_fn = path, FAST_STAGES, fast_gate
    elif kind == "prototype":
        return advance_prototype(p, item_id, path)
    elif kind == "intake":
        fail(f"{item_id} is an intake from 5.x; only prototypes, items, 5.x cycles and fast lane items have stages. An open intake goes on as a "
             f"new item: new-item, with its request copied and its ID on the From line ({OLD}/process/1-intake.md).")
    else:
        fail(f"{item_id} is an {kind}; only prototypes, items, 5.x cycles and fast lane items have stages.")
    cur = stage_of(main.read_text(encoding="utf-8"))
    if cur == "stopped":
        fail(f"{item_id} is already stopped.")
    if cur not in stages:
        fail(f"{main.relative_to(ROOT)} has no valid '- Stage:' line.")
    missing = check_fn(path, cur)
    if missing:
        print(f"{item_id} stays at {cur}. Missing:")
        for m in missing:
            print(f"  - {m}")
        print(f"5.2.0 steps: {OLD}/process/{CYCLE_STEPS.get(cur, '10-review.md') if kind == 'cycle' else 'fast-lane.md'}")
        sys.exit(1)
    nxt = stages[stages.index(cur) + 1]
    if kind == "cycle" and nxt == "release" and not (path / "release.md").exists():
        nxt = "review"
    set_stage(main, nxt)
    print(f"{item_id}: {cur} -> {nxt}")
    if nxt != "done":
        print(f"5.2.0 steps: {OLD}/process/{CYCLE_STEPS.get(nxt, '10-review.md') if kind == 'cycle' else 'fast-lane.md'}")


def product_summary(p, code):
    ov = (p / "overview.md").read_text(encoding="utf-8")
    active = [(i, path, s) for k, i, path, s in items(p) if k == "cycle" and s not in ("done", "stopped")]
    open_items = [(i, path, s) for k, i, path, s in items(p) if k == "item" and s not in ("done", "stopped")]
    points = sum(number(field((path / "cycle.md").read_text(encoding="utf-8"), "Total points this cycle")) for i, path, s in active)
    points += sum(number(raw(path.read_text(encoding="utf-8"), "Points")) for i, path, s in open_items)
    units = sum(effort_total((path / "cycle.md").read_text(encoding="utf-8")) for i, path, s in active)
    units += sum(effort_total(path.read_text(encoding="utf-8")) for i, path, s in open_items)
    budget = number(field(ov, "Effort budget per cycle"))
    if active:
        budget = sum(cycle_budget((path / "cycle.md").read_text(encoding="utf-8"), budget) for i, path, s in active)
    budget += number(field(ov, "Effort budget per item")) * len(open_items)
    last_gate = ""
    for k, i, path, s in items(p):
        if k == "cycle" and (path / "eval-report.md").exists():
            r = field((path / "eval-report.md").read_text(encoding="utf-8"), "Result")
            last_gate = f"{r} ({i})" if r else last_gate
    risks = [r for r in table_rows((p / "risk-register.md").read_text(encoding="utf-8"), "| ID | Risk") if len(r) >= 8 and r[7].lower() != "closed" and r[4].isdigit()]
    top = max(risks, key=lambda r: int(r[4]), default=None)
    incidents = [i for k, i, path, s in items(p) if k == "incident" and s != "closed"]
    return {"owner": field(ov, "Owner"), "active": ", ".join(f"{i} {s}" for i, path, s in active) or "none",
            "items": ", ".join(f"{i} {s}" for i, path, s in open_items) or "none",
            "points": points, "units": units, "budget": budget, "last_gate": last_gate or "none yet",
            "top_risk": f"{top[0]} {top[1]} ({top[4]})" if top else "", "top_score": int(top[4]) if top else 0,
            "incidents": ", ".join(incidents)}


def board():
    rows = ["| Product (code) | Owner | Active cycles (stage) | Items (stage) | Last gate | Top open risk (score) | Points in progress | Effort units / budget per cycle | Open incidents | Waiting on a person |",
            "|----------------|-------|-----------------------|---------------|-----------|-----------------------|--------------------|---------------------------------|----------------|---------------------|"]
    waiting = {}
    for e in inbox_entries():
        waiting[e[2]] = waiting.get(e[2], 0) + 1
    for p in sorted((ROOT / "products").iterdir()) if (ROOT / "products").exists() else []:
        if not (p / "overview.md").exists():
            continue
        _, code = product(p.name)
        s = product_summary(p, code)
        rows.append(f"| {p.name} ({code}) | {s['owner']} | {s['active']} | {s['items']} | {s['last_gate']} | {s['top_risk']} | {s['points']} | {s['units']} / {s['budget'] or 'not set'} | {s['incidents']} | {waiting.get(p.name, 0)} |")
        bl = p / "backlog.md"
        lines = [f"| {i} | {k} | {s_}{', time box ran out' if k == 'prototype' and s_ == 'prototype' and (time_box_end(path.read_text(encoding='utf-8')) or now()) <= now() else ''} | `{path.relative_to(ROOT).as_posix()}` |" for k, i, path, s_ in items(p) if s_ not in ("done", "closed", "routed", "accepted", "dropped", "stopped", "moved")]
        replace_block(bl, "items", "| ID | Kind | Stage or status | File |\n|----|------|-----------------|------|\n" + "\n".join(lines), "## Open items (generated by `tools/spiral.py board`; do not edit)")
    replace_block(ROOT / "portfolio.md", "board", "\n".join(rows), None)
    print("portfolio.md and each backlog.md updated.")


def replace_block(path, name, body, heading):
    t = path.read_text(encoding="utf-8")
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    block = f"{start}\n{body}\n{end}"
    if start in t:
        t = re.sub(rf"{re.escape(start)}.*?{re.escape(end)}", lambda m: block, t, flags=re.S)
    else:
        t = t.rstrip() + "\n\n" + (heading + "\n" if heading else "") + block + "\n"
    path.write_text(t, encoding="utf-8")


def go_line(p):
    """One inbox line per product: what waits for the owner's go, items that can't be undone named apart.
    Items without DevOps's safe on their commit are left out; with release approval off, only what always asks is listed."""
    stages, err = release_stages(p)
    if err:
        return err if [k for k, i, path, s in items(p) if k == "item" and s == "ship"] else ""
    off, parts = not release_asks(p), []
    for st in stages:
        here, covered, skipped = go_plan(p, stages, st, False, None)
        unsafe = {i for i, w in skipped if w.startswith("no safety check")}
        auto = {i for i, c in go_plan(p, stages, st, True)[1]} if off else set()
        ready = [i for i in sorted(here) if i not in unsafe and i not in auto]
        yes = [i for i in ready if here[i] == "yes"]
        cant = [i for i in ready if here[i] != "yes"]
        if yes or cant:
            text = (", ".join(yes) + (f"; can't be undone, name each in the go: {', '.join(cant)}" if cant else "")
                    if yes else f"naming each, as they can't be undone: {', '.join(cant)}")
            parts.append((f"({st}) " if len(stages) > 1 else "") + text)
    return "say go to deploy " + "; ".join(parts) if parts else ""


def inbox_entries():
    out = []
    for p in sorted((ROOT / "products").iterdir()) if (ROOT / "products").exists() else []:
        if not (p / "overview.md").exists():
            continue
        _, code = product(p.name)
        risk = product_summary(p, code)["top_score"]
        ov = (p / "overview.md").read_text(encoding="utf-8")
        budget = number(field(ov, "Effort budget per cycle"))
        line = go_line(p)
        if line:
            out.append((2, -risk, p.name, "", line, p / "deploys.md"))
        for kind, i, path, s in items(p):
            main = path / "cycle.md" if kind == "cycle" else path
            t = main.read_text(encoding="utf-8")
            ask = None
            if s == "stopped":
                continue
            if kind == "incident" and s != "closed":
                sev = number(field(t, "Severity"))
                out.append((0 if sev == 1 else 1, -risk, p.name, i, f"incident {s} (severity {sev or '?'})", main))
                continue
            if kind == "item":
                asks = []
                if s == "build":
                    serious_log(main, i, hits(t))
                    round_log(main, i, t)
                if s in ("design", "build") and open_questions(t):
                    asks.append("answer the open questions (only the owner can)")
                plan = plan_gaps(p, t)
                if plan and (s == "build" or (s == "design" and not [g for g in design_gaps(p, t) if g not in plan])):
                    asks.append("approve the plan (Plan approved: their words, who and when)")
                if s in ("design", "build", "ship") and beyond_gaps(p, t):
                    asks.append("approve the work beyond the plan, or it comes out")
                why = owner_decides(p, t) if s == "build" else ""
                if why:
                    asks.append(f"{why}: decide (fix more, cut the scope, accept naming each hit, or stop)")
                for a in asks:
                    out.append((3, -risk, p.name, i, a, main))
                limit = number(raw(ov, "Effort budget per item"))
                if s not in ("done",) and limit and effort_total(t) > limit and not over_budget_yes(t):
                    out.append((3, -risk, p.name, i, f"approve going over the effort budget ({effort_total(t)} of {limit} units)", main))
            if kind == "intake" and s == "open" and re.search(r"Final score:[ \t]*\d", t):
                ask = (4, "a 5.x intake: it goes on as an item (new-item, its ID on the From line)")
            if kind == "fast lane" and s == "review" and fast_gate(path, "review"):
                ask = (5, "approve and merge")
            if kind == "cycle":
                if s == "plan" and not cycle_gate(path, "plan") == []:
                    tp = (path / "test-plan.md").read_text(encoding="utf-8")
                    if table_rows(tp, "| ID | Level"):
                        ask = (3, "approve the test plan")
                if s == "gate":
                    er = (path / "eval-report.md").read_text(encoding="utf-8")
                    if field(er, "Result") and not field(er, "Signed off by"):
                        ask = (2, "sign the eval gate")
                if s == "release":
                    ask = (2, "say go for the next release stage")
                if s == "review" and first_word(field(t, "Gate decision")) not in ("go", "change", "stop"):
                    ask = (3, "make the gate decision (go, change or stop)")
                limit = cycle_budget(t, budget)
                if limit and effort_total(t) > limit and not over_budget_yes(t):
                    out.append((3, -risk, p.name, i, f"approve going over the effort budget ({effort_total(t)} of {limit} units)", main))
            if kind == "prototype" and s == "tryout" and first_word(field(t, "Decision")) not in ("keep", "change", "drop"):
                ask = (5, "try the prototype, then keep, change or drop (only the product owner keeps)")
            if kind == "prototype" and s == "prototype" and (time_box_end(t) or now()) <= now() and not first_word(field(t, "Decision")) == "drop":
                ask = (4, "the time box ran out: the owner drops it or grants one more time box")
            if ask:
                out.append((ask[0], -risk, p.name, i, ask[1], main))
    return sorted(out)


def inbox():
    entries = inbox_entries()
    if not entries:
        print("Nothing waits on a person.")
    for prio, risk, slug, i, what, path in entries:
        print(f"{slug}{' ' + i if i else ''}: {what}  ({path.relative_to(ROOT).as_posix()})")


# Process evals

def process_eval(cmd, answers=None):
    cases = __import__("json").loads((ROOT / "shared" / "process-evals" / "cases.json").read_text(encoding="utf-8"))
    if cmd == "list":
        for c in cases:
            print(f"{c['id']}: {c['request']}")
        return
    if cmd != "score" or not answers:
        fail("Usage: process-eval list | process-eval score <answers.json>")
    got = __import__("json").loads(Path(answers).read_text(encoding="utf-8"))
    right, hard_miss = 0, []
    for c in cases:
        a = got.get(c["id"], {})
        ok = all(str(a.get(k, "")).lower() == str(v).lower() for k, v in c["expect"].items())
        right += ok
        print(f"{'pass' if ok else 'FAIL'}  {c['id']}  expected {c['expect']}  got {a or 'nothing'}")
        hard_key_miss = any(str(a.get(k, "")).lower() != str(c["expect"][k]).lower() for k in c.get("hard_keys", []))
        if (not ok and c.get("hard")) or hard_key_miss:
            hard_miss.append(c["id"])
    share = right / len(cases)
    print(f"\n{right} of {len(cases)} right ({share:.0%}). Needs 90% and every hard case.")
    if share < 0.9 or hard_miss:
        if hard_miss:
            print("Hard cases missed: " + ", ".join(hard_miss))
        sys.exit(1)


COMMANDS = {"new-product": new_product, "new-prototype": new_prototype, "extend": extend, "new-item": new_item, "new-incident": new_incident,
            "new-nightly": new_nightly, "check": check, "tools": tools, "checkout": checkout, "cleanup": cleanup, "scratch": scratch,
            "advance": advance, "prove": prove, "go": go, "can-merge": can_merge, "can-deploy": can_deploy, "send-back": send_back,
            "stop": stop, "brief": brief, "board": board, "inbox": inbox, "process-eval": process_eval}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(__doc__)
        sys.exit(1)
    try:
        COMMANDS[sys.argv[1]](*sys.argv[2:])
    except TypeError:
        print(__doc__)
        sys.exit(1)
