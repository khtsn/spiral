# Agent instructions for <Product name>

Put this file at the root of the product's code repo, saved as both `AGENTS.md` (read by Codex) and `CLAUDE.md` (read by Claude), with the same content.

## No-prose rule
This file is kept short on purpose. Rules a machine can check live in lints, types, tests and CI, not here. Prose stays only if blinded ablation shows it helps (shared/best-practices/no-prose-rule.md).

## Before any UI work
1. Read the design system: <path or link to design-system.md>.
2. Use its tokens and existing components. Never hard-code colours, sizes or spacing that have a token.
3. If you need a new component, token or pattern, stop and ask. Do not invent one.
4. Follow the accessibility rules in section 7.

## Best practices to follow
Link only the files that matter for this repo:
- shared/best-practices/coding-standards-<language>.md
- shared/best-practices/prompts-and-agents.md
- shared/best-practices/testing.md
- shared/best-practices/security.md
- shared/best-practices/git-and-reviews.md

## Comments
Follow shared/best-practices/no-comments.md: no narration, commented-out code or workaround comments; fix surprising code instead of explaining it; never suppress a lint or type rule that protects correctness.

## Before saying done
Follow shared/best-practices/prove-it-works.md: run the feature, read the real value, read the diff. Report the commands you ran and their output.

## Writing
Follow shared/best-practices/writing.md for docs, PR descriptions, commits and UI text. Run `python3 -I shared/best-practices/tools/unslop_lint.py <changed files>` before committing.

## Before any code
- Work test first, as in the test plan. Do not change approved tests.

## Commands
- Install:
- Run locally:
- Unit tests:
- Integration tests:
- Lint and format:
