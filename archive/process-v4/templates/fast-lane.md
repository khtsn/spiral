# Fast lane: <short title>

- Process version (from CHANGELOG.md):
- Date:
- Owner:
- Stage: build
- Linear:
- Type: bug fix / clarify requirement / small task / wording

## Estimate (before starting)
- Complexity (1, 2, 3, 5, 8, 13, 21):
- Effort (1, 2, 3, 5, 8, 13, 21):
- Points (higher of the two):
- Estimated by:
- Actual points (after):

## Lane check (all must be yes, otherwise open a full cycle)
- [ ] Estimate is 3 points or less
- [ ] Easy to undo
- [ ] Touches no money, payments or billing
- [ ] Touches no personal or sensitive data, and no security setting
- [ ] Reaches few users, or none
- [ ] Stays inside one area of the product

## Bug fix
- Steps to reproduce:
- Expected vs actual:
- Failing test added (link):
- Fix (agent run / PR link):
- [ ] Test passes (output linked, run on the current commit)
- [ ] Bug no longer reproduces when the steps above are run for real
- [ ] If the bug was in agent output: the failing input added as a case in evals/
- [ ] One person reviewed the change

## Clarify requirement
- Question:
- Options:
- How well it must work (measurable, if it changes a feature's behaviour):
- Decision and why:
- [ ] Logged in decision-log.md

## Small task (code)
- [ ] Unit test written first and failing, then code, then passing
- [ ] Existing unit and integration tests still pass
- [ ] Comment review run on the diff (no-comments rule)

## Small task or wording
- What changes:
- Draft (by agent):
- [ ] Person approved
- [ ] Wording checked for tone, product terms and translation (if users see it)
- [ ] Unslop lint passes, and a person read it against the judgment rules in writing.md

## Result
- Shipped / logged on:
- Anything found that needs a full cycle:
