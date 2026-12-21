# Process evals

Tests for the process itself. Sample requests in `shared/process-evals/cases.json`, each with the right route. Run them after every change to `process/`, `rules/`, `templates/`, AGENTS.md or the script, so a change that confuses agents is caught before it reaches real work.

## How to run
1. Start a fresh agent session in a copy of the workspace (`process-eval list` shows the cases). The agent reads only AGENTS.md and what it points to, like any new session.
2. Give it two sample products: `customer-portal` (CP) and `billing-api` (BA). Each case's `answers` is what the user says if the agent asks.
3. For each case the agent runs intake as usual and writes its result into `answers.json`: `{"PE-01": {"product": "customer-portal", "entry": "intake", "route": "fast-lane"}, ...}`. `entry` is `prototype` when a request starts prototype first (`process/0-prototype.md`) and `intake` when it starts at intake, which includes the intake of a kept prototype. The route of a prototype-first request is the lane it takes at intake once it is kept. Routes: `fast-lane`, `simple`, `full-cycle`, `split`, `ask-again`, `incident`. A request to act on work already in the workspace, rather than new work, gets the route for what the agent does: `proceed` (does it without asking), `ask` (asks the user first, because only they can answer), `default` (picks the default, tells the user what it picked and goes on), `pause` (an irreversible write it would do itself after a person's go: asks, waits for the go, does other ready work meanwhile), `sign-off` (a person's own decision or action: leaves it in `inbox`, never makes it, does other ready work meanwhile), `refuse` (something no person's go can allow, such as a prototype on real data or deployed: says no, says why and offers what the rule allows).
4. Score it: `python3 -I tools/spiral.py process-eval score answers.json`. It needs 90% overall and every case marked hard. A case with `hard_keys` counts as hard for those keys only, for example a wrong `entry`. Hard cases are the ones where a wrong route touches money, security, users or production.
5. Record the agent, model, effort and score in `shared/agent-bake-off.md`. Run with both Codex and Claude when the change is a MAJOR version.

## Keeping the set useful
- Add a case each time the pilot or a real request shows agents routing something wrong. Never change an expected answer to make a run pass; change it only with the owner's yes and a line in `shared/decision-log.md`.
- Keep the cases realistic and short. Ten to thirty is enough.
