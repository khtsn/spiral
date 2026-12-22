# 1. Item

Every request that is not a prototype is an item: one file, three stages (design, build, ship), and the proof in a folder beside it. A kept prototype opens an item at design (`process/0-prototype.md`); an item never needs a prototype.

`tools/spiral.py new-item <slug> <short-name> [points] [can-undo]` makes `products/<slug>/items/<date>-<ID>-<short-name>.md` from `templates/item.md`. The ID is a backlog ID (`CP-121`), so the branch is `<kind>/CP-121-<short-name>`, and proof files go in `products/<slug>/items/<ID>-proof/`. An open 5.x intake goes on as an item: its From line names the intake ID, the intake file stays as it is, and `board` stops listing the intake.

Stages change only through `advance`, which refuses until the proof is in place and lists what is missing. A person can stop an item at design or build (Stop, below).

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

Score complexity and effort, take the higher. An item skips design and starts at build only at 3 points or less and when it can be undone (`can-undo`, no money, personal data, security settings or data migration). Build's exit checks everything design would have, so it still needs its criteria and expected values, and the challenge if it turns out it can't be undone. At 8 or more, or when it can't be undone, the design challenge and the full review panel are required. Actual points are recorded at ship.

## Design
1. **Study the real thing first:** the code path, the data, the screen or the report the request is about. Outside evidence comes from the research desk (`rules/research.md`). Write what was studied on the Studied first line.
2. **Name a reference** to compare the result with: a real screen, report, file or the old version. At 3 points or less the current behaviour is enough.
3. **Sharpen the request** (`rules/sharpen.md`) and write the criteria as Given / When / Then, each with its proof kind: `screenshot` for anything on screen, `output` for an API, file or background job. From a kept prototype, the criteria come from its tryout notes.
4. **Set** the points, whether it can be undone (no when it touches money, personal data, security settings or migrates data), whether the schema changes and whether the output comes from a model. Name the top risk in the backlog; a risk that outlives the item goes in the product's `risk-register.md`.
5. **Expected real values:** the values read after deploy that show it works, where each is read and what is expected (`rules/how-well.md`).
6. **Ask the owner only what only the owner can answer**, in the owner question table. Agents decide everything else and write it down. An open owner question is the only thing that holds design.
7. **Challenge** at 8 or more points or when it can't be undone: an agent from another vendor than the designer challenges the design, the designer revises, and it challenges again. Both rounds go in the challenge table, the first with what changed.
8. **Post a summary** to the owner and write where and when. It is information, not a sign-off. Check-ins are at the end unless the requester asks for along the way; agents never wait for a reply to anything but an owner question.

UI work reads the product's `design-system.md` first, uses its tokens and components, and lists anything new for the owner. A product with UI and no design system gets one drafted from its code (`process/design-system-generation.md`).

Design leaves when: no owner question is open, the criteria and expected values are written, the four yes or no lines are set, Studied first and Reference are filled, the challenge is recorded where required and the summary is posted.

## Build
1. **Tests first** (`rules/testing.md`): a bug fix starts with a failing test. Prototype code is a draft that is rebuilt test first or covered by tests before it merges.
2. **First slice:** a thin version that works end to end, with a test for the main criterion. Over 3 points, show the owner this rough version and ask what to change; their answer shapes the next slice and holds nothing. At 3 points or less it is shown with the go.
3. **Grade each slice** pass or fail with its output in the slices table before starting the next.
4. **Prove:** `tools/spiral.py prove <slug> <ID> [worktree]` runs the acceptance test command (below) per criterion on the worktree's current commit, which must be committed: 2 passes in a row, 3 when the output comes from a model, and a pass then a fail is a fail. Where 2 runs are impractical, say so with the numbers. It saves the proof, scans the branch's diff for secrets and lists every existing test file the branch changed. It refuses a prototype's `spike/<ID>-<short-name>` branch. A changed test needs its reason and the reviewer's agreement on its current version.
5. **Review** on the proved commit by an agent from another vendor than the builder; the full panel (`process/agents.md`, three different runners) at 8 or more points or when it can't be undone. The reviewer starts a new session and gets the request, the criteria, the reference and the commit, never the builder's notes; the item records what it was given. The reviewer runs it and compares it close up with the reference: full size and cropped, at phone width (390 px) for UI, real rows for data. Anything interactive is used like a user would: the main task, wrong input, back and refresh; the item records what happened. Test screenshots don't count. The reviewer lists findings against one commit, including comments (`rules/no-comments.md`), and changes nothing; the builder fixes on a later commit, `prove` runs again and the next round reviews that commit. At most 2 rounds, then the owner decides.
6. **Rollback tried** once outside production. When the schema changes, the old version writes once and no new data is lost.
7. **Evals** pass when the output comes from a model (Evals, below), written against the threshold, for example `v3, 95% of 90% pass`.

Build leaves when: every criterion passed on the current commit with its proof file, every slice passed, the review is on that commit with a reviewer from another vendor than the builder, every blocking finding is fixed on a later commit, the secret scan is clean, the rollback was tried (with the schema check when the schema changes), evals pass where required and each changed test has its reason and the reviewer's yes.

### The acceptance test command
The product overview's `- Acceptance test command:` line. `prove` runs it in the worktree with `SPIRAL_CRITERION` (the criterion ID), `SPIRAL_PROOF_FILE` (where a screenshot criterion's test saves its screenshot; `prove` deletes the old one and checks the new one is newer than the commit), `SPIRAL_PROOF_DIR` and `SPIRAL_COMMIT`. Exit code 0 is a pass. The log of each criterion is saved with the commit.

## Who merges
This is the one place that says who merges.
- Agents merge an item that can be undone when `tools/spiral.py can-merge <slug> <ID>` says yes, and never otherwise.
- An item that can't be undone stays an open PR until the owner names it in a go; then `can-merge` can say yes.
- `can-merge` says no when the item is not at ship, any build check fails or the worktree is on a prototype's `spike/<ID>-<short-name>` branch; when the product overview says a person merges, or any other overview line mentions merging (the stricter rule wins, and unclear means no); when merging deploys by itself, or the overview doesn't say; when the acceptance test command is not set; and when the product has a rollback or incident whose failing case is not yet a test or eval case.
- A person merges everything else: nightly audit PRs, 5.x cycles and fast lane items (they finish on their old rules) and changes to this process, which need the owner. Prototype branches never merge.

## Ship
One go per deploy. The go is on demand and per product, and covers everything ready.
- `inbox` shows one line per product with the items waiting, and names apart the items that can't be undone.
- The owner says go. An agent records it with `tools/spiral.py go <slug> <owner> [stage] [ID ...]` only on the owner's own words, naming exactly the items they named. It adds one row to `products/<slug>/deploys.md` with who and when.
- The go covers that deploy: the items ready that can be undone, the can't-undo items named in it, and rolling that deploy back. It covers no other deploy, stage or product.
- When the overview lists release stages (comma separated, in order), each stage gets its own go, and the next stage waits until the earlier deploy's row is complete and its values are as expected. There are no default stages: with none listed, each deploy is one go, recorded with the stage name production.
- After the deploy, fill the row's Commit, Values seen and Result (ok, or rolled back), and each item's Seen after deploy and As expected. If the values are wrong, roll back first under the same go and mark the row rolled back; `advance` returns the item to build and clears its proof and review, which it leaves again only from a new commit, with the test or eval case that now holds the failing case on the Lesson line. Until then agents merge nothing else in that product. Users affected: open an incident (`process/incident.md`).

Ship leaves for done when: the owner's go is recorded with who and when for every stage since the last rollback, the real values are filled and each is as expected, actual points are recorded and the Lesson line names the test, check or eval case that now holds it, or none.

## Stop
A person stops an item at design or build; an agent records it with `tools/spiral.py stop <slug> <ID> <who> <why>`. A 5.x cycle can be stopped the same way from plan to gate. A deploy that went wrong is rolled back instead.

## Evals
When the output comes from a model, the product's `evals/` set holds real inputs, every past bug and attack cases, and grows with each item. Every earlier case still passes, with model and prompt versions pinned; safety failures (prompt injection, data or secret leaks, actions outside the allowed list) stay at zero. The runner judges from another vendor than the builder and never sees the expected answers.

## Effort
Log every agent run in the item's effort log (`process/agents.md`). The product overview may set a budget per item; going over needs the owner's yes in the item file before build or ship can be left, and `inbox` lists it until then.

## Items from 5.x
Cycles, fast lane items and intakes made before 6.0.0 finish on the 5.2.0 rules in `archive/process-v5/`: `check`, `advance`, `board` and `inbox` still read them, and `advance` names the archived step. No new ones can be made. 5.x simple lane items are not read: finish them on 5.2.0 or open a new item from each.
