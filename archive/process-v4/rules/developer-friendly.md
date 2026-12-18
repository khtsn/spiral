# Developer-friendly code

A new developer, or a new agent session, should go from clone to a passing test in under 30 minutes, and from reading a file to changing it safely without asking anyone. Slop is code that works today and costs every reader after.

## How well (measure each quarter, rules/how-well.md)
| Quality | Measured by | Must | Target |
|---------|-------------|------|--------|
| Time to first passing test | A new person or fresh agent session, clone to green, timed | 60 min | 30 min |
| Setup steps | Commands in the README to install, run and test | 5 | 3 |
| Test suite speed | Unit tests on a laptop | 5 min | 1 min |
| CI matches local | Failures in CI that pass locally, per month | 2 | 0 |

## Practices
- One command each to install, run, test and lint, named the same in every repo (for example `npm run setup`, `dev`, `test`, `lint`). The README lists them first.
- One way to do each thing. Before adding a helper, search for an existing one and reuse it (`rules/prompts-and-agents.md`, subtraction first).
- Names say what a thing is or does. No `utils`, `helpers`, `manager`, `common` or `misc` files: put the function next to what uses it, or name the module for its job.
- Small files and functions with one job. A file past about 300 lines or a function past about 50 needs a reason.
- Types at every boundary, and errors that say what failed and what to do next (`rules/coding-standards/`).
- Configuration in one place, with every setting documented by its type and a working example file. No secrets in it (`rules/security.md`).
- Dependencies are few and earn their place. Adding one is noted in the PR with why the standard library or an existing package won't do.
- Dead code, unused exports and commented-out code are deleted, not kept "just in case" (`rules/no-comments.md`).

## Code slop to reject in review
- Two helpers that do the same thing, or a copy of a block that already exists.
- Wrappers that only pass through, interfaces with one user, factories for one type, options nobody sets.
- A catch-all try/except or catch that hides the real error.
- Guards and fallbacks for cases that can't happen, instead of a type that rules them out.
- Generated boilerplate kept because it was generated: files, tests or docs nobody needs.
- A PR that adds more surface (files, state, APIs, settings) than the change needs (`rules/git-and-reviews.md`).

## Checks, not prose (rules/no-prose.md)
Turn each practice into a check where the repo's tools allow it, and record which ones run in `templates/repo/ci-checks.md`:
- Unused code and exports: the linter or a dead-code tool (for example knip, ts-prune, vulture).
- Duplicate code: a copy detector in CI (for example jscpd) with a threshold.
- File and function size: lint rules (for example max-lines, max-lines-per-function).
- Banned file names: a CI step that fails on `utils`, `helpers`, `misc` and `common` files.
- Setup time: a fresh-clone job in CI that runs the README commands as written.
