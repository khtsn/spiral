# No-prose rule

Audit unstructured agent-facing text in scope, replace enforceable rules with executable code, types, lints, or tests, and keep only prose that proves its value under blinded ablation.

Scope defaults to the repository root, or to the directories and files the caller names.

## What counts as agent-facing text
Anything an agent reads as guidance: AGENTS.md, CLAUDE.md, system and task prompts, rule files, design-system.md, files in shared/best-practices/, READMEs and code comments written to steer agents.

## Audit steps
1. **Inventory.** List every agent-facing text file and passage in scope. One row per rule or passage in the audit table below.
2. **Classify each passage.**
   - **Enforceable:** a machine can check it (naming, formatting, banned imports, token use, file layout, required tests, permissions, API shapes, secrets).
   - **Not enforceable:** judgment, context or intent a machine can't check (why the product exists, trade-offs, tone).
   - **Dead:** duplicated, outdated or contradicted by the code.
3. **Replace enforceable rules with executable checks.** Pick the strongest that works:
   - **Types or schemas** (the wrong thing can't be written)
   - **Lint rules or formatter config** (custom rules allowed)
   - **Tests** (unit, integration, architecture or snapshot tests)
   - **CI or pre-commit checks** (secret scanning, dependency rules, design-token checks)
   - **Permissions** (tool scopes, branch protection)
   Each check must fail on a deliberate violation before the prose is deleted. Then delete the prose; at most leave a one-line pointer to the check.
4. **Delete dead text.**
5. **Test the remaining prose with blinded ablation.** For each remaining passage (or group):
   - Run the same eval tasks twice: with the passage, and with it removed. Same agent, model, effort and task set; at least 20 tasks, each run 3 times where results vary.
   - Graders (person or judge agent) don't know which variant produced which output.
   - **Keep** only if the variant with the passage scores better on the agreed measure (task pass rate, review issues, design-system violations) by more than run-to-run noise, with no regression on cost or safety.
   - **Remove** if there is no measurable gain. Shorter context is a gain in itself.
6. **Record** every passage and its outcome in the audit table, and log the audit in the decision log.

## Audit table
| Passage (file and first words) | Class (enforceable / not / dead) | Replaced by (check, file path) | Check fails on violation? | Ablation result (with vs without) | Kept / removed |
|--------------------------------|----------------------------------|--------------------------------|---------------------------|------------------------------------|----------------|

## When to run it
- When new agent-facing prose is added: it goes through steps 2 to 5 before merge.
- Each quarter per repo, with the agent bake-off.
- When an agent breaks a written rule: the fix is a check, not more prose.

## Who runs it
- Audit agent: Claude, Opus 5.5 at high effort, or the bake-off winner for review work. It may write checks and tests on a branch and run ablations in a sandbox.
- A person approves deletions of prose and merges the new checks.
