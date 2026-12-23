# Testing

## TDD in practice
1. Write one failing test for the next small behaviour. Run it; see it fail for the right reason.
2. Write the least code that passes it.
3. Clean up with all tests green. Commit.
Commit tests before or with the code, never after.

## A good test case
- Tests one behaviour, named for it: `rejects_refund_over_order_total`.
- Given / When / Then is readable without the code.
- Fast and repeatable: no real network, clock or randomness in unit tests (inject them).
- Fails with a message that says what went wrong.
- Covers the edge: empty, too long, wrong type, missing permission, tool error.

## By level
- **Unit:** pure logic, prompt builders, output parsers. Milliseconds each.
- **Integration:** agent plus tools, API, database. External services mocked or sandboxed.
- **System:** full flow in staging, plus evals on the eval set.
- **Acceptance:** one per acceptance criterion, approved by the owner before code.

## Agent output
- Deterministic checks (format, schema, permissions) must always pass.
- Quality is judged on the eval set against thresholds set in Plan. Run varying cases 3 times.
- Every bug in agent output adds its input to the eval set.

## Smells
- Tests that only pass when run in a certain order.
- Snapshot tests nobody reads.
- Mocking the thing under test.
- A test changed in the same commit as the code it checks, without a reason in the commit message.
