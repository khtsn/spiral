# Test plan: Cycle NN <name>

- Product:
- Spec link:
- Written by (agent or person):          Reviewed by (a person):
- [ ] Reviewed and approved BEFORE any production code is written

## Test-first order (TDD)
1. **Acceptance tests first**, from the spec's acceptance criteria, during Plan. Each criterion becomes at least one test written as Given / When / Then.
2. **Person reviews the tests**, not the code. Agreeing on the tests is agreeing on what "done" means.
3. **Red:** for each behaviour, the build agent writes a failing unit or integration test.
4. **Green:** it writes the smallest code that makes that test pass.
5. **Refactor:** it cleans up with all tests still passing.
6. Repeat until every acceptance test passes.

Rules for agents:
- Tests are committed before the code they cover (the history must show it).
- An agent may not change, skip or delete an approved test to make it pass. Changing an approved test needs a person's sign-off and a note in the decision log.
- A bug fix starts with a failing test that reproduces it.

## Test levels
| Level | What it checks | Agent-specific examples | Who writes | When it runs | Must pass |
|-------|----------------|-------------------------|------------|--------------|-----------|
| Unit | One function or component alone, fast, no network | Prompt builder, output parser, tool input validation, permission checks | Build agent, test first | Every commit | 100% |
| Integration | Components working together | Agent calling its tools, APIs, database; external services mocked or sandboxed | Build agent, test first | Every pull request | 100% |
| System | The whole product end to end in a staging setup | Full agent runs on the eval set: accuracy, safety, cost, latency | Eval agent | Before the eval gate | 100% deterministic tests; evals meet thresholds |
| Acceptance | The spec's acceptance criteria, from the user's view | Given / When / Then scenarios, plus a person trying it | Spec agent writes, owner approves | At the eval gate | Every criterion |

Agent output is not always the same twice. So:
- **Deterministic tests** (unit, integration, most system checks) must pass every time.
- **Evals** (quality of agent output) pass on a threshold over the eval set, set in Plan. Run each case 3 times when results vary, and count a case as passed only if it passes every run.

## Test cases
| ID | Level | Acceptance criterion or behaviour | Given | When | Then | Status (red / green) |
|----|-------|-----------------------------------|-------|------|------|----------------------|

## How-well targets
Each must and target from the cycle plan has a test or eval check here (performance test, eval threshold, usability check, monitoring alert).

| Quality | Must | Target | Checked by (test ID or eval) |
|---------|------|--------|------------------------------|

## Coverage targets
- Every acceptance criterion has at least one acceptance test.
- Every new behaviour has a unit test written before its code.
- Every tool the agent can call has an integration test, including a refused or failing call.
- Every past bug has a regression test.
- New code unit coverage: at least 80% (set per product in overview.md if different).
