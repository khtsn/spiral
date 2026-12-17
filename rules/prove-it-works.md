# Prove-it-works rule

Adapted from the `principle-prove-it-works` skill in cursor/plugins (pstack).

Before anyone (agent or person) says a task is done, they verify it against the real thing: run the feature, read the actual value, inspect the diff.

## What counts as proof
- Running the feature the way a user or caller would, and seeing the expected result.
- Reading the actual value: the database row, the API response, the rendered screen, the file contents.
- Reading the diff itself, not the agent's summary of it.
- Test and eval results from a run on the current commit, with the output visible.

## What does not count
- "It compiles" or "the build is green" on its own.
- An agent's report that it did the work, or that tests pass, without the run output.
- Cached or old output, file timestamps, screenshots from an earlier commit.
- A test that never failed. A new test must be seen failing before the fix (TDD red step).

## When a check fails
Suspect the way you observed it before the system: wrong environment, wrong branch, stale cache, wrong account, mocked service. Confirm the observation is sound, then debug the system.

## Script the check
- Prefer a deterministic script that reruns the comparison over a one-time look.
- Keep its output where a person can see it: linked in the cycle file, eval report or PR.
- Commit the script when the trail must be auditable later, for example for anything touching money, data, security or many users.

## Where it applies
| Step | Proof required |
|------|----------------|
| Build, each item | Run output of the relevant tests on the current commit; the feature run once end to end |
| Fast lane | The fix seen working (bug no longer reproduces), plus test output |
| Simple lane | One proof file per acceptance criterion, made by `prove` on the current commit, checked by a person at the look |
| Eval gate | Every checkbox backed by a link to run output, not a statement |
| Prototype review | The prototype run in front of the reviewer, or a recording of it |
| Agent reports | Include commands run and their output; "done" without output is sent back |
