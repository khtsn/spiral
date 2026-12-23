# Item: <short title>

- Process version (from CHANGELOG.md):
- Date:
- Owner:
- Stage: design
- From (who asked, where; the prototype or 5.x intake ID when it came from one):
- Request (copied word for word):
- Check-ins (at the end, or along the way when the requester asks): at the end
- Plan approved (the owner's words in quotes, who and when; or off, when the product's plan approval is off and the item can be undone):
- Beyond the plan (work the approved plan doesn't cover, with the owner's words in quotes, who and when; or none): none
- Points (1, 2, 3, 5, 8 or 13; split 21 first):
- Can be undone (yes, or no when it touches money, personal data, security settings or migrates data):
- Right answer unclear (yes or no; yes, or can't be undone, means two builds):
- Schema changes (yes or no):
- Output comes from a model (yes or no):
- Bug fix test (for a bug fix, the command that runs its new test, which must fail on the commit before the fix; none otherwise):
- Designed by (agent, model):
- Builder (agent, model, effort):
- Second build (when two builds are needed, the second Maker's agent, model, branch and commit; never merged):
- Pull request (link):
- Actual points:
- Lesson (the test, check or eval case that now holds it, or none):

Stages, checks and who does what: `process/1-item.md` and `process/agents.md`. Stages change only through `advance`, `send-back` and `stop`.

## Design
- Studied first (the real code path, data or screen, and the scout's evidence):
- Reference to compare with (a live screen, real records, a real message, a standard; at 3 points or less the current behaviour):
- Sharpened request and plan (what will be built and how, as the owner approved it):

| Owner question | Answer |
|----------------|--------|

| Challenge round | Challenger (agent, model) | What it found | What changed |
|-----------------|---------------------------|---------------|--------------|

| ID | Criterion (Given / When / Then) | Proof kind | Proof file | Result | Commit |
|----|---------------------------------|------------|------------|--------|--------|

| Value | Where it is read | Expected | Seen after deploy | As expected (yes / no) |
|-------|------------------|----------|-------------------|------------------------|

| Deploy | Value | Seen there | As expected there (can-deploy copies them here when the next stage passes) |
|--------|-------|------------|-------------------------------------------------------------------------|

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

## Compare
- Compared (the same real inputs, a masked copy never committed, through the old and the new version and through both builds; or nothing to compare, only for one build with no old version, and why):

| Difference | Seen in | Intended or fixed | Why (the plan line or owner answer that says so, or the commit that fixed it) |
|------------|---------|-------------------|-------------------------------------------------------------------------------|

## Attack (the review)
- Round (1 or 2; after round 2 a serious hit still open goes to the owner):
- Owner's call after round 2 (fix more, cut the scope, accept naming each hit, or stop; the owner's words in quotes, who and when):
- Commit reviewed:
- Given to the reviewer (request, plan, criteria, reference and commit; never the Maker's notes):
- Cases listed before the diff (where the attacker's own cases are, written before it opened the diff or the Maker's tests):
- Tried and compared (what was run, the reference full size and cropped, phone width for UI; for anything interactive the main task, wrong input, back and refresh, and what happened):
- Failed because of the bug (for a bug fix, the attacker's yes that its new test failed on the commit before the fix because of the bug, not an import or a crash):

| Reviewer (agent, model) | Can be undone, as they see it |
|-------------------------|-------------------------------|

| ID | Hit | File and line | Serious (yes / no) | Failing test | Found on (commit) | Fixed in (commit) |
|----|-----|---------------|--------------------|--------------|-------------------|-------------------|

## Ship
- Safety check (DevOps writes safe or not safe at the proved commit, then rollback, backup, order and timing, then a semicolon, who and when):

## Effort log (process/agents.md)
| Run | Role | Agent | Model | Effort | Units |
|-----|------|-------|-------|--------|-------|

- Over budget? (owner's yes if so):
