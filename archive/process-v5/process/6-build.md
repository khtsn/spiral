# 6. Build

Quadrant 3 of the cycle.

## Testing and TDD
Tests are written before code. The order is: acceptance tests from the spec during Plan, a person approves them, then the build agent works test first (red, green, refactor) for each behaviour. Use `templates/cycle/test-plan.md`.

| Level | Checks | Runs |
|-------|--------|------|
| Unit | One function alone: prompt builders, output parsers, tool input checks | Every commit |
| Integration | Agent with its tools, APIs and database, external services mocked | Every pull request |
| System | The whole product end to end in staging, including agent evals | Before the eval gate |
| Acceptance | The spec's acceptance criteria as Given / When / Then, plus the owner trying it | At the eval gate |

Rules for agents: tests are committed before the code they cover, a bug fix starts with a failing test, prototype code (`process/0-prototype.md`) is a draft that is rebuilt test first or covered by tests before it merges, and no agent may change, skip or delete an approved test to make it pass without a person's sign-off. Deterministic tests must always pass; agent output quality passes on the eval thresholds set in Plan.

## Rules while building
- No narration, commented-out code or workaround comments (`rules/no-comments.md`).
- Follow the design system, coding standards and other files in `rules/`.
- Writing in docs, PR descriptions and commits follows `rules/writing.md`.
- Agents work on a branch. Only a person merges.

Next: `process/7-verify.md`.
