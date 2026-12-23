# Rules

Short rules that people and agents follow on every product. A product's own folder overrides anything here, and says so in its `overview.md`.

## Keeping this folder healthy
- Each file stays under about 2 pages. Delete what is outdated.
- A new or changed rule comes from a cycle review or an incident, needs the owner's approval, and is logged in `shared/decision-log.md` and `CHANGELOG.md`.
- Each repo's AGENTS.md and CLAUDE.md link only the rules that matter for that repo.
- Review the folder each quarter with the agent bake-off. This folder is agent-facing, so it goes through the no-prose rule too.

## Files
| File | Covers | Used at step | Owner | Last reviewed |
|------|--------|--------------|-------|---------------|
| sharpen.md | Restate requests deeper, not bigger | 1 Intake | | |
| research.md | Research desk: live search, strong model, cross-vendor fact-check, supervised runs | 1 Intake, 4 Plan, 5 Risk, 8 Eval gate | | 2026-12-18 |
| how-well.md | Measurable targets for how well a feature must work | 1 Intake, 4 Plan | | |
| testing.md | TDD and good test cases at each level | 4 Plan, 6 Build | | |
| prompts-and-agents.md | Writing prompts and tools; what agents must never do | 3 Delegate, 6 Build | | |
| code-mode.md | Write one script for many tool calls; return only the result | 3 Delegate, 6 Build | | 2026-12-17 |
| security.md | Secrets, personal data, prompt injection | 5 Risk, 6 Build | | |
| no-comments.md | No narration in code; comment review | 6 Build, 7 Verify | | 2026-12-18 |
| writing.md | Unslop writing rule and its lint | 6 Build, 7 Verify | | |
| developer-friendly.md | Clone to green in 30 minutes; code slop to reject; checks for it | 4 Plan, 6 Build, 7 Verify | | |
| user-friendly.md | Main task done unaided; UI slop to reject; accessibility and token checks | 1 Intake, 4 Plan, 6 Build, 7 Verify | | |
| prove-it-works.md | Verify against the real thing before calling anything done | 7 Verify, 8 Eval gate, simple lane prove | | 2026-12-18 |
| no-prose.md | Agent-facing rules become checks; prose kept only if ablation shows it helps | 7 Verify, quarterly | | 2026-12-17 |
| git-and-reviews.md | Branches, commits, pull requests, review checklist | 6 Build, 7 Verify | | 2026-12-18 |
| coding-standards/typescript.md | TypeScript: types over casts, boundary validation, exhaustiveness | 6 Build, 7 Verify | | |
| coding-standards/ | One file per language or framework, copied from `coding-standards/_template.md` | 6 Build | | |
