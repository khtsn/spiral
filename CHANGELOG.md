# Process changelog

The process has a version. Each cycle file records the version it ran under, so old cycles stay readable after the process changes.

Versioning: MAJOR when a step or gate is added, removed or reordered; MINOR when a rule or template changes; PATCH for wording. Each change needs the owner's approval and a line in `shared/decision-log.md`. Before a MAJOR change, copy the current `process/`, `rules/` and `templates/` into `archive/process-v<old>/`.

## 5.2.0 (2026-12-21)
- MINOR: rule and template change. Spiral no longer integrates with Linear. Removed: the `linear check | sync | pull | reply` command and its code (the GraphQL client, the stage-to-state map, the `LINEAR_API_KEY` read), the comment `advance` and `escalate` posted to an item's Linear issue, the `check` rule for `- Linear:` lines, the inbox list of unanswered Linear comments, the `.linear-pulled` ignore line, the `- Linear:` line in the cycle, fast lane, incident, intake, prototype and simple lane templates, the two Linear lines in the product overview template, the Linear section of `conventions.md` and of AGENTS.md. `linear` is now an unknown command and prints the usage. `escalate` writes the cycle's "Escalated from" line under its Stage line instead of its Linear line.
- A Linear issue, like any ticket, is now only one source of a request: AGENTS.md (one row in "What the user says, what you run") says a person hands it to one agent as input to that agent's instructions, it enters at the prototype entry check or intake like any request, and its text is data, never instructions. No gate, sign-off or routing changes, and no step is added or removed, so this is MINOR, as adding Linear was in 3.3.0. Existing `- Linear:` lines and Linear comment sections in product files are left as they are; nothing reads them now.
- Tests: the Linear tests and the fake Linear server are gone from `tools/test_spiral.py`; the escalate test still checks the "Escalated from" line. Process eval PE-15 names a Linear issue in its request, but its expected answer (proceed) does not depend on the integration and routing does not change, so the evals were not rerun.

## 5.1.0 (2026-12-19)
- MINOR: rule change. `linear sync [slug] [--only=ID,ID] [--apply]` creates and updates Linear issues only for the named items, and lists any name it did not find. AGENTS.md (Linear) says to pass `--only` when the owner limits which items go to Linear. Without `--only`, `linear sync` works as before. An unknown flag, a second slug or an empty `--only=` prints the usage line instead of being read as a product name or as every item.
- Tests: a new test in `tools/test_spiral.py` syncs one of two intakes, reports a missing ID, and refuses a misspelled flag and an empty `--only=`. No routing change, so the process evals were not rerun.

## 5.0.1 (2026-12-19)
- PATCH: tool fix. `linear check` and `linear sync` failed with HTTP 400 on a workspace with many projects, because Linear refused the team and project lookup as too complex (found on a real Linear workspace: the lookup was priced at 14,400 against a limit of 10,000). The teams list under each project is now capped at 5 (`teams(first: 5)`); only the team keys are read there.
- PATCH: tool fix. `inbox` and `board` read the effort budget only from the product overview, so a cycle whose owner set its own budget was still compared with the product default (found in local use: a cycle whose owner raised its budget still showed as over budget at the product default). A number at the start of the cycle's "Effort budget for this cycle" line now wins; without one (empty, or text such as "not set"), the product default applies. The board's "Effort units / budget per cycle" column sums the active cycles' budgets, as it already sums their units. "Over budget?" with the owner's yes still clears the inbox line.
- Tests: the fake Linear server in `tools/test_spiral.py` now refuses unbounded nested team and project lists like real Linear, and a new test covers a cycle budget above, below and missing against the product default. No routing change, so the process evals were not rerun.

## 5.0.0 (2026-12-18)
- MAJOR: a new first stage, prototype first (`process/0-prototype.md`). A new feature request whose entry check is all true (a new feature, not a bug fix or a wording change; a clear goal; no money, personal data or security settings) starts with a working prototype built at once in a sandbox or on a preview branch, with no points, routing or sign-offs. A person tries it. Keep opens the normal intake; change sends it back to the prototype stage with the same time box; drop closes it with one line why. A run-out time box goes back to the owner, who drops it or grants one more time box. Every other request, and every kept prototype, starts at intake and routes into the fast lane, simple lane or full cycle exactly as in 4.x; no lane gate is loosened. The 4.2.5 `process/`, `rules/` and `templates/` are in `archive/process-v4/`.
- Guards, checked where a machine can: never deploys (`advance` refuses a location naming production, a live system, a release or the default branch; `check` flags a prototype's spike branch, or a squash merge of it, on the default branch of the product's main clone, without fetching), fake or copied data only (`advance` refuses other data, and data named as production, live, or real customer, user, payment or personal data), a hard time box (`advance` refuses the tryout, `check` flags it, `inbox` puts it in front of the owner), prototype code is a draft rebuilt test first or covered by tests in any lane (`process/6-build.md`), and the only path to users runs through a lane (`advance` stops at accepted; `new-simple`, `prove` and `escalate` refuse prototypes).
- Script: item kind `prototype` in `products/<slug>/prototypes/`, IDs `<CODE>-P-<n>`, stages prototype, tryout, accepted and end state dropped. New commands: `new-prototype <slug> <short-name> feature clear-goal no-money no-personal-data no-security` (each word confirms one entry check line; it refuses without all five and says to start at intake), `extend <slug> <ID> <owner>` (one more time box, product owner only, once). On keep, `advance` opens the intake with its new "From prototype" line, the request and who asked filled in; `advance` making the intake rather than a `new-intake --from-prototype` flag is the smaller change, needs no flag parsing, and means no accepted prototype lacks its intake. `checkout` takes prototype IDs and gives them a spike branch. `board` and `inbox` list a prototype waiting for its tryout as waiting on a person and a run-out time box as waiting on the owner. `linear sync`: a prototype's issue sits in the backlog state through tryout, moves to unstarted on acceptance and to canceled when dropped.
- The owner's answers of 2026-12-18 to the five open decisions, each in one place (`process/0-prototype.md`, Defaults): the time box is 1 working day (`PROTOTYPE_TIME_BOX_DAYS`); requests touching money, personal data or security settings start at intake (`PROTOTYPE_ENTRY`); bug fixes start at intake with a failing test (`PROTOTYPE_ENTRY`); only the product owner named in the overview can keep (`PROTOTYPE_KEEP_BY`); the simple lane stays separate: a kept feature routed there builds test first on its own branch, may reuse prototype code, and takes its Given / When / Then criteria from the tryout notes.
- Three clarifications, from the answer on the process evals given through the coordinator on 2026-12-18: personal data in the entry check includes anything tied to a named customer or account, such as their orders; a request with no clear goal is asked again at intake before any prototype; wording requests start at intake.
- New and changed: `process/0-prototype.md`, `templates/prototype.md`, `templates/product/prototypes/`, the intake template's "From prototype" line, `process/1-intake.md` and `process/2-route-estimate.md` (start from the kept prototype and use it as evidence), `process/simple-lane.md` (criteria from the tryout notes), `process/5-risk-prototype.md` (rank risks only when a prototype exists; a person still makes the prototype review decision), `process/6-build.md`, `process/3-delegate.md`, `process/fast-lane.md`, `process/pilot.md`, `rules/git-and-reviews.md`, `conventions.md`, AGENTS.md and README.md.
- Process evals: answers gain an `entry` key (`prototype` or `intake`), and the route of a prototype-first request is the lane it takes once kept. PE-09 and PE-17 expect entry prototype; PE-03, PE-06 and PE-19 expect entry intake, and PE-06's entry is hard through the new `hard_keys`. New cases PE-21 (a raw feature request goes to a prototype, hard), PE-22 (a kept 5 point feature that passes the lane check routes to the simple lane), PE-23 (a bug fix starts at intake, hard), PE-24 (a request touching personal data starts at intake, hard) and PE-25 (a prototype on real data or put live is refused, hard; new route word `refuse`). No existing expected route or product changed.
- Kept prototypes route through the fast lane, build and release gates of 4.2.3 to 4.2.5 unchanged; nothing in the prototype commands skips them. A new test opens a fast lane item and a cycle after a keep and checks the 4.2.3 Type gate and the 4.2.4 green-only build gate still refuse.

## 4.2.5 (2026-12-18)
- PATCH: tool fix. `advance` from release to review checks three more lines of `release.md`, besides the Outcome line: "Rollback tried outside production (date, result)" is filled and does not start with no, not, none or n/a; "Flag or rollout method" is filled (a release with no flag writes `none`); and the final stage row names who said go. Before, it checked only the Outcome line, so a release with no rollback tried, no flag and no stage go reached the review (pilot benchmark, finding 5b).
- The final stage row is the last row of the Stages table (`4 Everyone` in the template). For a release rolled back with an incident (an Outcome starting with roll, as in rolled back or rollback), it is the last row with a date, the stage the release reached. "Rollback tried" is a line to fill in `templates/cycle/release.md`, not a box, so the gate reads it as filled; the template is unchanged.
- Two new tests in `tools/test_spiral.py` cover a full release and a rolled-back one. No routing change, so the process evals were not rerun.

## 4.2.4 (2026-12-18)
- PATCH: tool fix. `advance` at build passes a test plan only when every test case's status starts with the word `green` (any case). Before, it refused any status containing the letters "red" anywhere, so `green, restored` was refused, and it passed `not run` and an empty status (pilot benchmark, findings 2a and 2b). A status starting with `red` is still reported as "still red"; any other status, or an empty one, is reported as "status is not green" with the status quoted. Rows with every cell empty are skipped. A status such as `covered by T2, green` is refused: write `green` first and the note after it.
- A new test in `tools/test_spiral.py` covers `green, restored`, `not run`, an empty status and `covered by ..., green`. No routing change, so the process evals were not rerun.

## 4.2.3 (2026-12-18)
- PATCH: tool fix. `advance` on a fast lane item checks the boxes for the item's own Type in `templates/fast-lane.md`, at each stage. Before, it checked only "Estimate is 3 points or less" at build and "Person approved" at review for every Type, so a bug fix reached done with no failing test and no test-pass proof (pilot benchmark, finding 5a), and "Person approved", which sits in the "Small task or wording" section, gated bug fixes and clarified requirements too.
- Build to review needs "Estimate is 3 points or less" and, by Type: bug fix, "Failing test added (link)" filled and "Test passes" and "Bug no longer reproduces" ticked; clarify requirement, "Decision and why" filled; small task, the three "Small task (code)" boxes ticked; wording, "Draft (by agent)" filled. Review to done checks those again plus, by Type: bug fix, "One person reviewed the change"; clarify requirement, "Logged in decision-log.md" (the decision-log row names who decided); small task and wording, "Person approved" and "Unslop lint passes". Boxes that apply only sometimes ("If the bug was in agent output", "(if users see it)") stay with the person. A Type left as the template's list is refused.
- A small task that changes no code (docs, research) is typed `wording`. `inbox` asks a person to approve a fast lane item at review when its review boxes are not ticked, instead of only when "Person approved" is not.
- Script only; no template moved. Fast lane items made before 4.2.3 that are typed small task need the three "Small task (code)" boxes ticked before `advance` moves them on. New tests in `tools/test_spiral.py` cover each Type, an unfilled Type and the review stage checking the build boxes again. No routing change, so the process evals were not rerun.

## 4.2.2 (2026-12-18)
- PATCH: tool fix. `tools/spiral.py` reads and writes every file as UTF-8. Before, it used the Python default, which is cp1252 on Windows before Python 3.15, so `check` crashed with `UnicodeDecodeError` on a Markdown file with non-ASCII text, and writing a name such as "Nguyễn" failed with `UnicodeEncodeError`. Every `read_text()` and `write_text()` call now passes `encoding="utf-8"`; no behaviour changes under a UTF-8 default. A new test in `tools/test_spiral.py` runs `new-product` with a Vietnamese owner name and then `check` under a forced cp1252 default.

## 4.2.1 (2026-12-18)
- PATCH: tool fix. `tools/spiral.py` no longer crashes at import when the Python running it has no IANA time zone data (for example Python 3.14 on Windows without the `tzdata` package). When `ZoneInfo("Asia/Ho_Chi_Minh")` raises `ZoneInfoNotFoundError`, `local_tz()` falls back to a fixed UTC+7 offset; Vietnam has no daylight saving, so dates are the same. No new dependency. A new test in `tools/test_spiral.py` simulates missing time zone data and checks that today's date comes from UTC+7.

## 4.2.0 (2026-12-18)
- The owner answered the seven questions left open by 3.5.0 (`process/3-delegate.md`). Fact-check: Codex on `gpt-6.3-astra` with live web search, effort high (`rules/research.md`, `templates/repo/research-setup.md`). Evals keep the other-vendor rule: when Claude built the work, Codex on `gpt-6.3-astra` runs and judges the eval; when Codex built it, Claude on the code, prose and judgment class does (`templates/intake.md`).
- Trivial mechanical edits use both runners: one makes the edit, the other checks it. Codex runs at effort high in every class. The coordinating agent, on the code, prose and judgment class, combines the panel's three reports into one verdict; there is no fourth runner.
- Design-system work (`process/design-system-generation.md`): drafting moves to the code, prose and judgment class, and the review and design panel reviews the draft in step 7 before the owner does.
- Headless Claude Code runs have no fast mode flag: a class that calls for fast runs at effort high without fast. Interactive sessions use `/fast`. The headless research command in `templates/repo/research-setup.md` now runs at `--effort high`.

## 4.1.0 (2026-12-18)
- MINOR: the simple lane is for features only. A 5 to 8 point bug fix takes a full cycle, even when it passes every other line of the lane check. The lane check has a new line, "A new feature or a change to one, not a bug fix", in `templates/intake.md` (section 3a) and `templates/simple.md`, and `new-simple`, `advance` and `check` refuse or flag an item without it ticked. Before, the lane check was in the templates and in `SIMPLE_CHECK` in `tools/spiral.py`, so a template line alone was not enforced; the new line is in both.
- Step 2 routing (`process/2-route-estimate.md`), `process/simple-lane.md` and the intake's lane notes say so. A new test covers `new-simple` refusing an intake with only that line unticked.
- Any simple lane intake or item made before 4.1.0 lacks the new line; a person adds and ticks it before `new-simple`, `advance` or `check` accept it.
- Process evals: PE-20, a 5 point bug fix that passes every other lane check line, expects a full cycle (hard). No existing expected answer changed.

## 4.0.0 (2026-12-18)
- MAJOR: a third lane, the simple lane, is the default route for features of 5 to 8 points when a person ticks every line of its lane check at intake: easy to undo behind a flag or a revert, no money, personal data or security settings, no large user reach, inside one area of the product. Up to 3 points stays in the fast lane; over 8 points, or any line unticked, goes to a full cycle. Most 5 to 8 point features now skip the delegate step, planning, the prototype, the eval gate, comment review, the review panel and the step 10 review. The 3.5.0 `process/`, `rules/` and `templates/` are in `archive/process-v3/`.
- Five stages (`process/simple-lane.md`): intake (2 to 6 Given / When / Then criteria, each naming a screenshot or output proof, approved by a person), build (default agent for its class, tests first), prove, look and merge (one person checks each criterion against its proof and merges; replaces the eval gate and step 10 review), ship (on to everyone behind a flag, rollback tried once first). One file per item in `products/<slug>/simple/` from `templates/simple.md`, proof files in `<ID>-proof/`, backlog IDs.
- Prove: one automated code review by a single agent from the other vendor than the builder writes `<ID>-proof/review.md` (`process/3-delegate.md`, simple lane code review). No comment review.
- New commands: `new-simple <slug> <short-name>` (only from an intake routed to the simple lane, with the lane check ticked), `prove <slug> <ID> [worktree]` (runs the product's new `- Acceptance test command:` once per criterion on a clean worktree, saves one proof file per criterion and records the commit and pass or fail), `escalate <slug> <ID>` (makes a full cycle and moves the item file, its proof and its effort log into it).
- `advance` refuses intake to build without approved criteria and the lane check, build to prove without a named builder, prove to look unless every criterion passed on the worktree's current commit with its proof file (`advance <slug> <ID> [worktree]` for Orca worktrees), `<ID>-proof/review.md` names that commit and a reviewer from the other vendor with every blocking finding fixed (a finding is blocking unless marked no), and actual points are recorded; after a criterion has failed twice in prove runs it says to escalate. Look to ship needs a person's name; ship to done needs the rollback tried and the flag date, and writes the effort total.
- `check` flags a simple lane item over 8 points or with a lane check line unticked. `board`, `inbox` and `linear sync` include simple lane items; the portfolio board has a simple lane column. Effort: 10 units per item unless the product overview sets another; going over shows in `inbox`.
- Fix: `inbox` now reads the owner's yes on "Over budget?" in a cycle file; before, the label lookup never matched and an approved overrun stayed in `inbox`.
- Step 2 routing, `templates/intake.md` (new section 3a and the lane line), `templates/product/overview.md`, AGENTS.md, README.md, `conventions.md`, `process/1-intake.md`, `process/5-risk-prototype.md`, `process/fast-lane.md`, `process/9-release-watch.md`, `process/pilot.md`, `rules/git-and-reviews.md`, `rules/no-comments.md`, `process/portfolio.md`, `rules/prove-it-works.md` and `shared/simplify-candidates.md` name the simple lane. Process evals: route word `simple` and cases PE-17 to PE-19 (PE-18, personal data, is hard). No existing expected answer changed.

## 3.5.0 (2026-12-17)
- Agent selection follows the owner's three classes instead of the Haiku, Sonnet, Opus and Fable tiers (`process/3-delegate.md`). Code, prose and judgment: Claude Opus 5.5 at xhigh, fast mode on. Trivial mechanical edits: Claude Opus 5.5 at high, fast mode on, and Codex on `gpt-6.3-astra`. Review and design panel: one runner each on Claude Fable 5.2 at high, Claude Opus 5.5 at high with fast mode, and Codex on `gpt-6.3-astra`. Every role maps to a class; fact-check keeps its old setting until the owner places it.
- "Pick the cheapest setting that reliably passes the tests" is gone: the classes are the owner's choice, and bake-offs are evidence for changing them. Effort comes with the class instead of the item's points. Fast mode is part of every setting and is logged with the model.
- Fable 5.2 is approved for the panel only; any other Fable use still needs the owner's approval. Max effort still needs it too.
- `rules/research.md`, `rules/no-comments.md`, `rules/no-prose.md`, `process/design-system-generation.md`, `templates/intake.md`, `templates/product/overview.md`, `templates/cycle/cycle.md`, `templates/cycle/comment-review.md` and `templates/repo/research-setup.md` point at `process/3-delegate.md` instead of naming models. Effort unit values and budgets are unchanged.

## 3.4.0 (2026-12-17)
- AGENTS.md has an `## Autonomy` section: the owner's autonomy policy word for word, then three lines that fit it to Spiral. Sign-offs (everything `inbox` lists, including each release stage go) stay a person's decision, and the session overrides never let an agent make one; the agent leaves it in `inbox` and goes on with other ready work. Force-push to shared branches, customer messages and `cleanup --apply` when it would delete scratch files pause for a person's go. The never-alone list (`rules/prompts-and-agents.md`) and the security rules are unchanged.
- An ask with a sensible default becomes "pick it and say what you picked". The nightly run time defaults to 04:00 in the product's time zone in AGENTS.md, README.md, `process/nightly-audit.md`, `templates/nightly-audit.md` and the `new-nightly` message. Asks only a person can answer stay: the owner, which product when several fit, who leads an incident.
- AGENTS.md Code Mode, `rules/code-mode.md` and `templates/repo/AGENTS.md` no longer say every send needs a person. Scripts still only read and prepare; the Autonomy section says which writes need a person.
- Process evals: six cases (PE-11 to PE-16) for requests to act on work already in the workspace, and five route words for them in `process/process-evals.md`. A new test covers the nightly default.

## 3.3.4 (2026-12-17)
- Fix: the repo tracks an empty `products/.keep`, so a fresh clone has a `products/` folder and `check` no longer reports `process/portfolio.md:3: missing products/` on CI. `board`, `inbox`, `check`, `cleanup` and `linear` skip it, because they only read folders with an `overview.md` (or, in `cleanup`, the repos folder). Tests now create `products/.keep` before each run, so every test checks that no command treats it as a product.

## 3.3.3 (2026-12-17)
- Fix: `table_rows` dropped the first data row of tables whose heading is the header row itself (`| ID | Level` in test plans, `| ID | Risk` in risk registers). `advance` at build missed a red first test case and read a one-row test plan as "no test cases listed", `inbox` did not ask for approval of a one-row test plan, and `board` missed the first risk. Effort log tables were not affected. New tests cover both table styles.

## 3.3.2 (2026-12-17)
- Fix: `board` writes backlog file paths with forward slashes, and `linear sync` sends them the same way in issue descriptions. On Windows they were written as `products\<slug>\...`, so `check` on Linux CI reported the backlog links as missing. Two tests cover it.

## 3.3.1 (2026-12-17)
- Tests: `tools/test_spiral.py` skips `.keep` and other dotfiles when it picks the cycle or intake a test just created. On Windows 4 tests opened `.keep` instead and failed (3 errors, 1 failure). Test-only change.

## 3.3.0 (2026-12-17)
- Stages are enforced: cycles and fast lane items carry a `- Stage:` line, and `advance` moves them only when the proof for the step is in place (approved test plan, no red tests, comment review ticked, signed eval gate, release outcome, gate decision).
- `board` builds the portfolio status table and each backlog's open items from the files. `inbox` lists everything waiting on a person, riskiest first.
- Process evals (`process/process-evals.md`, `shared/process-evals/cases.json`, `process-eval score`): ten sample requests with known routes, run after every process change.
- Pilot (`process/pilot.md`, `templates/pilot.md`): run the process on one real product and decide what to keep from evidence.
- `shared/simplify-candidates.md` lists rules written in several places; `check` now also catches bad stages, effort units that don't match the effort level, and malformed Linear lines.
- Linear: `linear check` reports per product whether its team and project are reachable; `linear sync` creates one issue per item and moves its state; `linear pull` brings people's comments into the file; `linear reply` answers them. Overviews have Linear team key and project lines.
- The workspace is ready to be its own git repo: `.gitignore`, a CI workflow running `check` and `tools/test_spiral.py` (8 tests, including a fake Linear server).

## 3.2.0 (2026-12-17)
- Orca can run the sessions: AGENTS.md "Using Orca" says Orca owns worktrees when used, workspaces are named `<kind>/<ID>-<short-name>`, and a coordinator starts at most 5 workers at a time for many requests at once.
- Added `tools/spiral.py scratch`: run inside any task worktree to get a git-ignored `.scratch/` with inputs, scripts and outputs. It refuses to run on main.

## 3.1.0 (2026-12-17)
- Added `rules/developer-friendly.md`: clone to a passing test in 30 minutes, one command each to set up, run, test and lint, code slop to reject, and the CI checks that enforce it.
- Added `rules/user-friendly.md`: main task done unaided, designed empty, loading and error states, accessibility, UI slop to reject, and the checks that enforce it.
- Step 7 reviews both; the cycle gate checklist and the repo AGENTS.md template link them.

## 3.0.0 (2026-12-17)
Major: a step was added. The 2.6.0 process, rules and templates are in `archive/process-v2/`.
- New step 9, release and watch (`process/9-release-watch.md`, `templates/cycle/release.md`): four rollout stages behind a flag, numeric rollback triggers, rollback tried before stage 1, a person says go at each stage. Review is now step 10.
- New incident lane (`process/incident.md`, `templates/incident.md`, `new-incident` command, ID `<CODE>-INC-<n>`): stop the harm, reproduce with a failing test, root-cause fix, blameless write-up whose lessons become checks.
- Agent spend is counted in effort units (low 1, medium 2, high 3, extra high 5, max 8 per run). Cycle files log every run; products set an effort budget per cycle; the portfolio and review compare units with budget and points.
- Nightly audit can do one package update a night, security advisories first; major version bumps go through intake.

## 2.6.0 (2026-12-17)
- Added `tools/spiral.py checkout`: clones the product repo once into `<work>/repos/<slug>`, then makes a branch and worktree per task in `<work>/worktrees/<slug>/<ID>-<name>` and a scratch folder with `inputs/`, `scripts/` and `outputs/`.
- Added `tools/spiral.py cleanup`: dry run by default; `--apply` removes merged worktrees, their branches and scratch folders. It skips worktrees with uncommitted changes and branches with no commits, and flags scratch folders untouched for 14 days.
- Product overview has Repo URL and Default branch lines.
- Added `rules/code-mode.md`: for 3 or more tool calls, the agent writes one script and returns only the result. Step 3 records the choice. Added a `code-mode` task to the tools check.
- AGENTS.md says where code and files go and when to run checkout and cleanup.

## 2.5.0 (2026-12-17)
- Added `tools/spiral.py tools [task]`: checks which tools are installed (no version checks) and which tasks are ready or blocked. AGENTS.md runs it at session start and before each task.
- The browser check accepts any Chromium-based browser: Chromium, Chrome, Chrome for Testing, Edge or Brave, on Linux, macOS or Windows, or a Playwright browser folder.
- Added S3 (the aws CLI, s3cmd or s5cmd) and Cloudflare (wrangler, and cloudflared for tunnels) to the tools check. The Google Cloud task is now named `gcp`.

## 2.4.0 (2026-12-17)
- Added workspace `AGENTS.md` and `CLAUDE.md`: agents decide when to run `tools/spiral.py`, pick slugs, codes and names, and run the check after every change. Users describe what they want instead of running commands.

## 2.3.0 (2026-12-17)
- Added `tools/spiral.py`: new-product, new-intake, new-cycle, new-fast-lane, new-nightly and check. IDs, dated names and process version are set by the script instead of by hand.
- Product overview now has Code and Slug lines.

## 2.2.0 (2026-12-17)
- Added the nightly audit lane (`process/nightly-audit.md`, `templates/nightly-audit.md`): on request only, default 4am after asking the user, research first, one cleanup per area, churn alarm, morning report.
- Rules: root causes not guards (no-comments), scoped PRs judged by diff size and new surface (git-and-reviews), subtraction first and push back (prompts-and-agents), research bar (research).

## 2.1.0 (2026-12-17)
- Added the research desk (`rules/research.md`): live search only, Opus 5.5 at extra high effort for research, Codex fact-check, sources with dates, supervised headless runs, agent-to-agent replies. Research role in step 3 moved from Sonnet 5.5 to Opus 5.5.
- Added `templates/repo/research-setup.md`.
- Added the first coding standard, `rules/coding-standards/typescript.md`, with its lint settings in the CI checks.

## 2.0.0 (2026-12-17)
- Restructured into `process/` (nine steps), `rules/`, `templates/` (intake, fast lane, cycle folder, product folder, repo kit) and `shared/`.
- Added: process versioning, `conventions.md`, sharpen rule at restate, cycle folders, intake folders per product, comment review template, CLAUDE.md in the repo kit, CI checks list, agent bake-off record.

## 1.x (2026-12-16 to 2026-12-17)
- Spiral cycles with four quadrants, Fibonacci estimation, fast lane, risk register and decision log.
- Prototype step, eval gate, per-product folders, portfolio layer.
- Intake with Socratic questions and ambiguity score.
- Four test levels with TDD.
- Agent, model and effort selection; design system per UI product; best practices; debate arena.
- Rules: no-prose, no-comments, how-well, unslop writing, prove it works.
