# Prototype: <short title>

- Process version (from CHANGELOG.md):
- Date:
- Owner:
- Stage: prototype
- From (who asked, where):
- Request (copied word for word):
- Item opened on keep:

Stage, guards, entry check and tryout: `process/0-prototype.md`. Stages change only through `advance`. No points or sign-offs until the product owner keeps it.

## Entry check
Written and ticked by `new-prototype`. If any line is not true, the request starts as an item instead.

## Guards
The agent ticks both before the tryout.
- [ ] Runs only in the sandbox or preview location below: never deployed, never merged to the default branch, never released
- [ ] Fake or copied data only: no production database, real customer data, real payment keys or production credentials
- Sandbox or preview location (a sandbox, or a preview branch spike/<ID>-<short-name>):
- Data used (fake or copied, and where it came from):

## Time box
Written by `new-prototype`. When it runs out, the owner drops the prototype or grants one more time box with `extend`.
- Time box start:
- Time box end:
- Extension granted by (the owner, once):
- Extension new end:

## Tryout
A person tries the prototype. On keep, the notes go into the new item, where design takes its Given / When / Then criteria from them.
- Tried by:
- Tryout notes:
- Decision (keep, change or drop):
- Decided by (only the product owner can keep):
- Drop reason (one line):

### Decisions (written by `advance`)
| Date | Decision | Decided by | Notes |
|------|----------|------------|-------|
