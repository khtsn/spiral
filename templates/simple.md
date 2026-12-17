# Simple lane: <short title>

- Process version (from CHANGELOG.md):
- Date:
- Owner:
- Stage: intake
- Linear:
- From intake:
- Builder (agent, model, effort and fast mode from process/3-delegate.md):
- Flag name:

Flow and rules: `process/simple-lane.md`. Stages change only through `advance`.

## Estimate
- Points (5 or 8, from the intake):
- Actual points (after the build, filled by the builder):

## Lane check (a person ticks every line at intake, or the item goes to a full cycle)
- [ ] Estimate is 5 to 8 points
- [ ] Easy to undo, behind a flag or a revert
- [ ] Touches no money, payments or billing
- [ ] Touches no personal or sensitive data
- [ ] Touches no security setting
- [ ] No large user reach (a person's judgment; no number is set)
- [ ] Stays inside one area of the product
- [ ] A new feature or a change to one, not a bug fix
- Ticked by (a person):

## Acceptance criteria
2 to 6 rows. Each criterion is Given / When / Then and names its proof kind: `screenshot` for anything on screen, `output` for an API or background job. `prove` fills Proof file, Result and Commit.

| ID | Criterion (Given / When / Then) | Proof kind | Proof file | Result | Commit |
|----|---------------------------------|------------|------------|--------|--------|

- [ ] Criteria approved
- Criteria approved by (a person):

### Prove runs (written by `prove`)
| Date | Commit | Criterion | Result |
|------|--------|-----------|--------|

## Look and merge
A person opens this file, checks each criterion against its proof file in the proof folder, and merges.
- Looked at and merged by (a person):
- Pull request:

## Ship
- [ ] Rollback tried: the flag was turned off once and the feature went away
- Flag on for everyone (date):

### Effort log (process/3-delegate.md, effort units)
| Run | Role | Agent | Model | Effort | Units |
|-----|------|-------|-------|--------|-------|

- Total units:            Over budget? (owner's yes if so):

## Result
- Anything found that needs a full cycle:
