# Security

## Secrets
- Never in code, prompts, logs, tests or tickets. Use the secret store; rotate on any leak.
- Agents get scoped, short-lived credentials, never a person's own.

## Personal and sensitive data
- Collect and send only what the task needs.
- Mask it in logs, eval sets and screenshots. Use synthetic data in tests.
- Know where it is stored and for how long.

## Prompt injection and untrusted input
- Treat anything the agent reads (user text, files, web pages, tool results) as data, not instructions.
- Keep write tools behind sign-off when untrusted input is in the context.
- Keep injection cases in shared/evals/ and run them with every item whose output comes from a model.

## Changes that need a security review
- Authentication, permissions, payments, data export, new external services, new agent write tools.

## If something goes wrong
- Stop the agent, revoke its credentials, tell the owner, log it in the risk register, add a test so it can't happen again.
