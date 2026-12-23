# 1. Item

Every request that is not a prototype is an item: one file, three stages (design, build, ship), and the proof in a folder beside it. A kept prototype opens an item at design (`process/0-prototype.md`); an item never needs a prototype.

`tools/spiral.py new-item <slug> <short-name> [points] [can-undo]` makes `products/<slug>/items/<date>-<ID>-<short-name>.md` from `templates/item.md`. The ID is a backlog ID (`CP-121`), so the branch is `<kind>/CP-121-<short-name>`, and proof files go in `products/<slug>/items/<ID>-proof/`. An open 5.x intake goes on as an item: its From line names the intake ID, the intake file stays as it is, and `board` stops listing the intake.

Stages change only through `advance`, which refuses until the proof is in place and lists what is missing. `send-back` steps back one stage, and a person can stop an item at design or build (Send back and stop, below).

## Flow
Bridge clarifies > one scout by default > plan with evidence > plan approval > build (once or twice) > compare > attack > fix > attack again > DevOps safety check > release approval > staging > production.

The roles and their rules are in `process/agents.md`; `tools/spiral.py brief <role> <slug> <ID>` prints them with the item's facts. Before the plan is approved, everything lives on Bridge's Orca item. The Spiral item is made from the approved plan (or the finished plan when plan approval is off), with the plan, the evidence and the owner's answers in it.

## Points
| Points | Complexity | Effort |
|--------|------------|--------|
| 1 | Trivial, one obvious change | Minutes to an hour |
| 2 | Simple, one known place | A few hours |
| 3 | Some logic, few unknowns | About a day |
| 5 | Several parts, some unknowns | Two to three days |
| 8 | Many parts or new tech | About a week |
| 13 | Cross-team or unclear design | More than a week |
| 21 | Too big to see clearly | Split it first |

Score complexity and effort, take the higher. An item skips design and starts at build only at 3 points or less and when it can be undone (`can-undo`, no money, personal data, security settings or data migration); it still needs its plan approval before `prove` runs. Build's exit checks everything design would have, so it still needs its criteria and expected values. Actual points are recorded at ship.

## Plan approval switch
The owner approves every plan unless they turned plan approval off for the product. Only their own words turn it off, on the overview's Plan approval line: `off: "no need to ask me", <owner>, <date and time>`, in one pair of quotes with none inside. An empty or missing line, one said twice, one that says anything more, or a date that isn't real or is in the future means ask; the date is read outside the quotes only. An item that can be undone then leaves design with `Plan approved: off`; one that can't be undone always needs the owner's words.

The release approval has no switch: it always asks the owner. An overview line that says release approval is off is read as ask, and `go` and `inbox` say so.

## Design
1. **Study the real thing first:** the code path, the data, the screen or the report the request is about. One scout by default (`process/agents.md`); outside evidence comes from the research desk (`rules/research.md`). Write what was studied on the Studied first line.
2. **Name a reference** to compare the result with: a real screen, report, file or the old version. At 3 points or less the current behaviour is enough.
3. **Sharpen the request** (`rules/sharpen.md`) into the plan, and write the criteria as Given / When / Then, each with its proof kind: `screenshot` for anything on screen, `output` for an API, file or background job. From a kept prototype, the criteria come from its tryout notes.
4. **Set** the points and the yes or no lines: can it be undone (no when it touches money, personal data, security settings or migrates data), is the right answer unclear, does the schema change, does the output come from a model. A bug fix names the command that runs its new test. Name the top risk in the backlog; a risk that outlives the item goes in the product's `risk-register.md`.
5. **Expected real values:** the values read after deploy that show it works, where each is read and what is expected (`rules/how-well.md`). Each value has its own name. A pipe inside a table cell is written `\|`.
6. **Ask the owner only what only the owner can answer**, in the owner question table. Agents decide everything else and write it down.
7. **Plan approval:** the owner approves the plan; the item records their words in quotes, who and when. Check-ins are at the end unless the requester asks for along the way. Work the approved plan doesn't cover goes on the Beyond the plan line and needs the owner's words too.

UI work reads the product's `design-system.md` first, uses its tokens and components, and lists anything new for the owner. A product with UI and no design system gets one drafted from its code (`process/design-system-generation.md`).

Design leaves when: no owner question is open, the plan, criteria and expected values are written, the five yes or no lines and the bug fix test are set, Studied first and Reference are filled and the plan approval is recorded (or off, where allowed).

## Build
1. **Tests first** (`rules/testing.md`). A bug fix's new test must fail on the commit before the fix: `prove` runs it there, with the branch's test files, and again at the fix, saves both outputs and removes its temporary worktree. Two limits: a test that fails only because it imports new code counts as failing, and the script can't tell an assertion from a crash, so the attacker confirms it failed because of the bug. Prototype code is a draft that is rebuilt test first or covered by tests before it merges.
2. **Build once or twice.** Twice when it can't be undone or the right answer is unclear: two Makers from different vendors, each in its own clone, blind to each other until both finish. The second build is a branch of its own with work on it; the first Maker's build goes on and the second one's branch never merges. Otherwise once.
3. **Rough version early:** first a thin version that works end to end, with a test for the main criterion. Over 3 points, show the owner this rough version and ask what to change; their answer shapes the rest and holds nothing.
4. **Prove:** `tools/spiral.py prove <slug> <ID> [worktree]` runs the acceptance test command per criterion on the worktree's current commit, which must be committed: 2 passes in a row, 3 when the output comes from a model, and a pass then a fail is a fail. Only the exit code of the command as it is set now counts, never what it prints. It runs the check command once, scans the branch's diff for secrets and lists every existing test file the branch changed or deleted; each needs its reason and the reviewer's yes on its current version. It refuses a prototype's `spike/<ID>-<short-name>` branch and the second build's branch.
5. **Compare,** by the first Maker: the same real inputs (a masked copy, never committed) through the old and the new version, and through both builds when there are two. Each difference is intended, with the plan line or owner answer that says so, or fixed, with its commit. Nothing to compare is allowed only for one build with no old version, with the reason.
6. **Attack:** the review, on the proved commit, by another vendor than the first Maker, in a new session that is not the second Maker's. One runner; the full panel of three (`process/agents.md`) when it can't be undone. It gets the request, the plan, the criteria, the reference and the commit (`brief attacker`), never the Maker's notes. Before it opens the diff or the Maker's tests, it lists its own cases. It runs the work and compares it close up with the reference: full size and cropped, at phone width (390 px) for UI, real rows for data; anything interactive is used like a user would (the main task, wrong input, back and refresh). Test screenshots don't count. It reviews comments too (`rules/no-comments.md`) and changes nothing.
7. **Hits:** each comes with its own ID (no two share one), a failing test and the commit it was found on, which stays as the attacker wrote it, and is serious or minor. Serious: money, data lost or doubled, access or privacy, a wrong result for a real user, or a criterion not met. Only the attacker sets it, and nobody lowers it after. Each hit has one row. A serious hit is open until Fixed in holds the commit of the fix, on the item's branch and later than Found on; anything else there counts as open. `prove` and `advance` confirm it with git and keep it in `serious.log`, which `go`, `inbox` and `send-back` read. An open one stops `advance`, `can-merge`, `go` and `can-deploy`, and `send-back` never clears it. Minor hits are listed and don't block. The Maker fixes, `prove` runs again and round 2 attacks that commit: each new commit reviewed is the next round, and the round never goes down.
8. **After round 2,** a serious hit still open goes to the owner, even with plan approval off. Their call goes in that hit's own row and covers only that hit: `accept: "their words", <owner>, <date and time>`, or `fix more: ...` for one more round. A later call is added after a semicolon, and the last one holds. An accept counts only after round 2. They can also send the item back to design (only the owner can by then) or stop it. A hit never becomes an open risk by default.
9. **Rollback tried** once outside production. When the schema changes, the old version writes once and no new data is lost. **Evals** pass when the output comes from a model (Evals, below), for example `v3, 95% of 90% pass`.

Build leaves when: the plan approval holds, every criterion passed on the current commit with its proof file, the check command passed there, the bug fix test failed before the fix and passes at it, the second build is recorded where required, every difference is explained, the attack is on that commit with its cases listed first, no serious hit is open (fixed, or accepted by the owner after round 2), the secret scan is clean, the rollback was tried and evals pass where required.

### The two commands
The product overview's `- Acceptance test command:` runs per criterion, in the worktree, with `SPIRAL_CRITERION`, `SPIRAL_PROOF_FILE` (where a screenshot criterion's test saves its screenshot; `prove` deletes the old one and checks the new one is newer than the commit), `SPIRAL_PROOF_DIR` and `SPIRAL_COMMIT`. Its `- Check command:` runs all tests, lint, types and the build in one command. Exit code 0 is a pass for both, and their logs are saved with the commit.

## Who merges
This is the one place that says who merges.
- Agents merge an item when `tools/spiral.py can-merge <slug> <ID>` says yes, and never otherwise. Merge before the release approval only when the item can be undone and merging doesn't deploy by itself; otherwise after it.
- One PR holds one item: `can-merge`, `go` and `can-deploy` refuse a PR that carries another, or any commit another item proved, tried or has at its branch's tip.
- An item that can't be undone stays an open PR until the owner names it in a go; then `can-merge` can say yes.
- `can-merge` says no when the item is not at ship, any build check fails, a serious hit is open, the worktree is on a prototype's spike branch or the second build's branch, or the PR is not in the product's repo (its Repo URL), its head is not the proved commit or its CI isn't green; when the product overview says a person merges, or any other overview line mentions merging (the stricter rule wins, and unclear means no); when merging deploys by itself, or the overview doesn't say; when the acceptance test command or check command is not set; and when the product has a rollback or incident whose failing case is not yet a test or eval case.
- A person merges everything else: nightly audit PRs, 5.x cycles and fast lane items (they finish on their old rules) and changes to this process, which need the owner. Prototype branches and second builds never merge.

## Ship
1. **Safety check:** DevOps (`brief devops`) writes safe or not safe at the proved commit, then rollback, backup, order and timing, then `; who, when`. Not safe sends the item back to build.
2. **Release approval:** `inbox` shows one line per product with the items waiting, names apart the items that can't be undone, and leaves out items without a safe check. Bridge asks with each item's ID and proved commit. The owner says go, and an agent records it with `tools/spiral.py go <slug> <owner> [stage] <ID> ...` only on the owner's own words, naming the items in merge order. It covers exactly the items it names, and is refused when it names none or when any of them can't be covered. It adds one row per item to `products/<slug>/deploys.md` with who, when and the item's commit; when an item's proved commit changes, the go no longer covers it.
3. **Stages:** the overview lists `production`, or `staging, production`; empty means production. With staging, one go adds a staging and a production row per item, and production waits until staging is deployed and every staging value is as expected. Each stage is judged by its own values. With any other list, `go` and `can-deploy` refuse and a person releases that product.
4. **Before each deploy,** `tools/spiral.py can-deploy <slug> <D#> [repo] [live commit]` runs on the item's merged commit. Items deploy one after another, in merge order: when the next one is merged already, check out this item's merge commit first. It runs the check command, then reads the row, the item and the overview again and judges those. It says yes only when that commit is one the default branch itself went through (not a branch's own commit), the acceptance proof holds for the command as it is set now, and it holds exactly the row's item on what is live (the commit of the latest deploy at that stage, when there is one), the check command passed without changing tracked files or the commit, the item has no serious hit or owner question open, and DevOps said safe for it. It clears Commit and Checked at when it starts and writes them on a yes. Squash merges work. Production gets the build that passed staging.
5. **After the deploy,** fill the row's Values seen, what was read with the time (later than Checked at, never in the future), and Result: ok, rolled back (with the time) or not deployed. Fill the item's Seen after deploy and As expected as read at this stage. Each `can-deploy` yes empties them, and for production it first copies them to the item's table for the staging deploy, so each stage is read on its own and the earlier values stay as evidence. A deploy that didn't happen is closed as not deployed, and its item can get a new go.
6. **Rollback:** a rollback or an incident cancels every deploy still waiting in the product. If the values are wrong, roll back first under the same go and mark the row rolled back; `advance` returns the item to build and clears its proof, attack, owner's calls, test approvals, evals, compare and safety check. It leaves build again only from a new commit, with the test or eval case that now holds the failing case on the Lesson line. Until then agents merge nothing else in that product. Users affected: open an incident (`process/incident.md`).

Ship leaves for done when: the go is recorded for every stage since the last rollback, `can-deploy` checked each deploy, the real values are filled for the last stage, read after its check, and each is as expected, actual points are recorded and the Lesson line names the test, check or eval case that now holds it, or none.

## Send back and stop
`tools/spiral.py send-back <slug> <ID> <who> <why>` takes ship back to build before a deploy (after one, roll it back instead), and build back to design. It clears the proof, attack, owner's calls, test approvals, evals, compare and safety check, and back at design the plan approval, so the owner approves the new plan. The hits stay. With a serious hit open after round 2, only the owner sends build back to design.

A person stops an item at design or build; an agent records it with `tools/spiral.py stop <slug> <ID> <who> <why>`. A 5.x cycle can be stopped the same way from plan to gate. A deploy that went wrong is rolled back instead.

## Evals
When the output comes from a model, the product's `evals/` set holds real inputs, every past bug and attack cases, and grows with each item. Every earlier case still passes, with model and prompt versions pinned; safety failures (prompt injection, data or secret leaks, actions outside the allowed list) stay at zero. The runner judges from another vendor than the builder and never sees the expected answers.

## Items from 5.x
Cycles, fast lane items and intakes made before 6.0.0 finish on the 5.2.0 rules in `archive/process-v5/`: `check`, `advance`, `board` and `inbox` still read them, and `advance` names the archived step. No new ones can be made. 5.x simple lane items are not read: finish them on 5.2.0 or open a new item from each.
