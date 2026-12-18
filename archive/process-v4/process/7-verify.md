# 7. Verify

Before the eval gate, on the cycle's diff.

## Comment review
Code explains itself through names, types, structure and tests. Build agents write no narration, commented-out code or workaround comments, and don't suppress lint or type rules that protect correctness. Before the eval gate, a separate comment reviewer audits the diff, deletes comments outside five exceptions (licence headers, external constraints we can't change, formatter directives, public API docs, issue links) and marks code needing a reshape as `MUST KILL`. The builder fixes root causes, and constraint comments become types, tests or lints with a person's approval. Procedure: `rules/no-comments.md`.

Record the result in `templates/cycle/comment-review.md`.

## Prove it works
Nothing is called done until it is verified against the real thing: run the feature, read the actual value, inspect the diff. "It compiles", an agent's own report, cached output and old screenshots don't count. When a check fails, suspect the way it was observed before the system. Script checks where possible and keep their output where a person can see it. Procedure: `rules/prove-it-works.md`.

## Developer-friendly and user-friendly
Review the diff for code slop (`rules/developer-friendly.md`) and, for UI changes, UI slop (`rules/user-friendly.md`). The checks named in each rule run in CI; the reviewer checks the rest and attaches screenshots of every changed screen in each state.

## Writing and other checks
Specs, PR descriptions, commits, release notes, prompts, agent instruction files and user-facing text follow `rules/writing.md`. The checkable rules (banned words, dashes, curly quotes, emoji, filler, chatbot phrases) run as a lint, `templates/repo/tools/unslop_lint.py`, in pre-commit and CI. The judgment rules are checked by a person or the reviewer agent.

## Agent-facing text
Agent-facing text (AGENTS.md, CLAUDE.md, prompts, rule files, design systems, best practices) is audited: enforceable rules become executable code, types, lints or tests, dead text is deleted, and the remaining prose stays only if it proves its value under blinded ablation. Scope defaults to the repository root, or to the directories and files the caller names. Procedure: `rules/no-prose.md`. New agent-facing prose passes this before merge, and when an agent breaks a written rule the fix is a check, not more prose.

Next: `process/8-eval-gate.md`.
