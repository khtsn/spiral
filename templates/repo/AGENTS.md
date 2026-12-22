# Agent instructions for <Product name>

Put this file at the root of the product's code repo. Codex reads `AGENTS.md`; Claude reads `CLAUDE.md`. Keep the two identical: `CLAUDE.md` in this kit only imports this file.

## No-prose rule
This file is kept short on purpose. Rules a machine can check live in lints, types, tests and CI, not here. Prose stays only if blinded ablation shows it helps (rules/no-prose.md).

## Before any UI work
1. Read the design system: <path or link to design-system.md>.
2. Use its tokens and existing components. Never hard-code colours, sizes or spacing that have a token.
3. If you need a new component, token or pattern, stop and ask. Do not invent one.
4. Follow the accessibility rules in section 7.

## Best practices to follow
Link only the files that matter for this repo:
- rules/coding-standards/<language>.md
- rules/prompts-and-agents.md
- rules/testing.md
- rules/security.md
- rules/git-and-reviews.md

## TypeScript
For `.ts` and `.tsx` files follow rules/coding-standards/typescript.md.

## Research
Research and fact-checks go through the research desk (rules/research.md): live web search, sources with dates, never from memory.

## Comments
Follow rules/no-comments.md: no narration, commented-out code or workaround comments; fix surprising code instead of explaining it; never suppress a lint or type rule that protects correctness.

## Code Mode
For 3 or more tool calls, write one script in the task's scratch `scripts/` folder and return only the result. Scripts read and prepare; they never send, delete, pay or merge. Which of those need a person: the workspace `AGENTS.md` (Autonomy) and `rules/prompts-and-agents.md`; who merges: the workspace `process/1-item.md` (Who merges). See the workspace `rules/code-mode.md`.

## Developer-friendly and user-friendly
Follow rules/developer-friendly.md (one way to do each thing, no utils files, no pass-through wrappers) and, for UI, rules/user-friendly.md (one main action per screen, designed empty, loading and error states, no decoration that doesn't serve the task).

## Before saying done
Follow rules/prove-it-works.md: run the feature, read the real value, read the diff. Report the commands you ran and their output.

## Writing
Follow rules/writing.md for docs, PR descriptions, commits and UI text. Run `python3 -I templates/repo/tools/unslop_lint.py <changed files>` before committing.

## Before any code
- Work test first, as in the test plan. Do not change approved tests.

## Commands
- Install:
- Run locally:
- Unit tests:
- Integration tests:
- Lint and format:
