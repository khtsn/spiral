# Simple lane

The default route for features of 5 to 8 points. Up to 3 points takes the fast lane (`process/fast-lane.md`); over 8 points, a bug fix, or any line of the lane check unticked, takes a full cycle (`process/3-delegate.md` onwards).

## Who it's for
A person ticks every line at intake (`templates/intake.md`, section 3a), or the item goes to a full cycle:
- The estimate is 5 to 8 points.
- Easy to undo, behind a flag or a revert.
- Touches no money, personal data or security settings.
- No large user reach. There is no number for this; it is the person's judgment.
- Stays inside one area of the product.
- A new feature or a change to one, not a bug fix. A 5 to 8 point bug fix takes a full cycle.

The intake also needs an ambiguity score of 3 or less, with Consequences at 0.

## One file per item
`tools/spiral.py new-simple <slug> <short-name>` makes `products/<slug>/simple/<date>-<ID>-<short-name>.md` from `templates/simple.md`, only from an intake whose route the owner confirmed as simple, with every lane check line ticked. The ID is a backlog ID (`CP-121`), so the branch is `feat/CP-121-<short-name>`. An item from a kept prototype gets this branch of its own and builds test first; it may reuse prototype code, never the prototype branch. Proof files go in `products/<slug>/simple/<ID>-proof/`.

## Five stages
Stages change only through `advance`, which refuses until the proof is in place and says what is missing.

1. **Intake.** Sharpen the request as usual, then write 2 to 6 acceptance criteria as Given / When / Then. When the item came from a kept prototype (`process/0-prototype.md`), the criteria come from its tryout notes: what the person did and what they expected to see. Each names its proof kind: `screenshot` for anything on screen, `output` for an API or background job. A person approves the criteria; that is the only planning step. No risk ranking, prototype or debate.
2. **Build.** The builder is the default agent and effort for its class (`process/3-delegate.md`); there is no delegate step. Name it on the Builder line. Tests first, from the criteria.
3. **Prove.** `tools/spiral.py prove <slug> <ID> [worktree]` (the worktree path is needed when Orca made it) runs the product's acceptance test command once per criterion on the worktree's current commit, which must have no uncommitted changes. It saves one proof file per criterion into the proof folder and records the commit, pass or fail per criterion and a line in the prove runs log. CI runs the unslop lint and the usual checks. There is no comment review. One automated code review by a single agent on another vendor than the builder (`process/3-delegate.md`, simple lane code review) writes `<ID>-proof/review.md`, which `prove` creates from `templates/simple-review.md`: the commit it reviewed and each finding marked blocking or not. The builder records actual points.
4. **Look and merge.** One person opens the item file, checks each criterion against its proof file, writes their name and merges. This replaces the eval gate and the step 10 review.
5. **Ship.** On to everyone behind the flag. Turning the flag off is the rollback; try it once before turning the flag on for everyone. `advance` to done writes the total effort units.

Who may merge or turn on the flag: AGENTS.md, Autonomy.

## The acceptance test command
The product overview's `- Acceptance test command:` line. `prove` runs it in the worktree once per criterion, with these environment variables:
- `SPIRAL_CRITERION`: the criterion ID, for example `AC2`.
- `SPIRAL_PROOF_FILE`: where a screenshot criterion's test saves its screenshot (`<ID>-proof/<criterion>.png`). `prove` deletes the old one first, then checks the test made a new one, newer than the commit.
- `SPIRAL_PROOF_DIR` and `SPIRAL_COMMIT`.

Exit code 0 is a pass. For an output criterion, `prove` saves the command's output, with the commit, as `<ID>-proof/<criterion>.log`. The screenshots come from the product's own tests; `prove` only checks they exist and are new.

## What `advance` checks
- Intake to build: 2 to 6 criteria, each with Given, When and Then and a proof kind; criteria approved by a person; the lane check ticked; 5 to 8 points.
- Build to prove: a builder is named.
- Prove to look (`advance <slug> <ID> [worktree]`): no criterion has failed twice; every criterion passed on the commit of the last prove run, which is still the worktree's commit, and has its proof file; `<ID>-proof/review.md` names that commit and a reviewer from the other vendor, and every blocking finding is marked fixed (a finding is blocking unless its Blocking cell says no); actual points are recorded.
- Look to ship: a person's name on the look.
- Ship to done: the rollback was tried and the flag is on for everyone.

A fix makes a new commit, so after a fix `prove` runs again and the reviewer reviews the new commit and marks each finding fixed or not.

## Effort
One effort log per item, with a fixed budget: 10 units unless the product overview sets another. Going over needs the owner's yes in the item file; until then `inbox` lists it, the same as for cycles.

## Escape hatch
The item moves to a full cycle when a criterion fails twice in prove runs (a rerun on the same commit counts), the estimate grows past 8 or the work touches anything on the lane check. `advance` refuses prove to look after a criterion has failed twice and says to escalate. `tools/spiral.py escalate <slug> <ID>` creates the cycle, moves the item file and its proof folder into the cycle folder, closes the item and copies its effort log into the cycle's, so nothing is lost. The branch keeps its name.

`check` flags a simple item over 8 points or with a lane check line unticked.
