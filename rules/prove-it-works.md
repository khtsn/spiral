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
- Keep its output where a person can see it: in the item's proof folder or the PR.
- Commit the script when the trail must be auditable later, for example for anything touching money, data, security or many users.

## Where it applies
| Step | Proof required |
|------|----------------|
| Build, each slice | Its grade, pass or fail, with the run output |
| Build, each criterion | One proof file from `prove` on the current commit (`process/1-item.md`, Build) |
| Review | The reviewer runs it and compares it with the reference (`process/1-item.md`, Build); test screenshots don't count |
| Ship | The real values seen after deploy, against the expected ones |
| Prototype tryout | The prototype run in front of the person, or a recording of it |
| Agent reports | Include commands run and their output; "done" without output is sent back |
