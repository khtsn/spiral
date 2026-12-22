# Item: <short title>

- Process version (from CHANGELOG.md):
- Date:
- Owner:
- Stage: design
- From (who asked, where; the prototype or 5.x intake ID when it came from one):
- Request (copied word for word):
- Check-ins (at the end, or along the way when the requester asks): at the end
- Points (1, 2, 3, 5, 8 or 13; split 21 first):
- Can be undone (yes, or no when it touches money, personal data, security settings or migrates data):
- Schema changes (yes or no):
- Output comes from a model (yes or no):
- Designed by (agent, model):
- Builder (agent, model, effort):
- Pull request:
- Actual points:
- Lesson (the test, check or eval case that now holds it, or none):

Stages, checks and who does what: `process/1-item.md`. Stages change only through `advance`; `stop` ends an item at design or build.

## Design
- Studied first (the real code path, data or screen):
- Reference to compare with (a live screen, real records, a real message, a standard; at 3 points or less the current behaviour):
- Sharpened request:
- Summary posted to the owner (where, when):

| Owner question | Answer |
|----------------|--------|

| Challenge round | Challenger (agent, model) | What it found | What changed |
|-----------------|---------------------------|---------------|--------------|

| ID | Criterion (Given / When / Then) | Proof kind | Proof file | Result | Commit |
|----|---------------------------------|------------|------------|--------|--------|

| Value | Where it is read | Expected | Seen after deploy | As expected (yes / no) |
|-------|------------------|----------|-------------------|------------------------|

## Build
- Rough version shown to the owner (what, where, when; at 3 points or less it is shown with the go):
- Rollback tried (date, how, result):
- Old version wrote and no new data was lost (date, result; when the schema changes):
- Evals (eval set version and result; when the output comes from a model):
- Secret scan (written by prove):

| Slice | What it does | Grade (pass / fail) | Output |
|-------|--------------|---------------------|--------|

| Date | Commit | Criterion | Result |
|------|--------|-----------|--------|

## Review
- Round (1 or 2; after round 2 the owner decides):
- Owner's call after round 2:
- Commit reviewed:
- Given to the reviewer (request, criteria, reference and commit; never the builder's notes):
- Tried and compared (what was run, the reference full size and cropped, phone width for UI; for anything interactive the main task, wrong input, back and refresh, and what happened):

| Reviewer (agent, model) | Can be undone, as they see it |
|-------------------------|-------------------------------|

| ID | Finding | File and line | Blocking (yes / no) | Found on (commit) | Fixed in (commit) |
|----|---------|---------------|---------------------|-------------------|-------------------|

## Effort log (process/agents.md)
| Run | Role | Agent | Model | Effort | Units |
|-----|------|-------|-------|--------|-------|

- Over budget? (owner's yes if so):
