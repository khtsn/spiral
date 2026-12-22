# Rules

Short rules that people and agents follow on every product. A product's own folder overrides anything here, and says so in its `overview.md`.

## Keeping this folder healthy
- Each file stays under about 2 pages. Delete what is outdated.
- A new or changed rule comes from an item's lesson or an incident, needs the owner's approval, and is logged in `shared/decision-log.md` and `CHANGELOG.md`.
- Each repo's AGENTS.md and CLAUDE.md link only the rules that matter for that repo.
- Review the folder each quarter with the agent bake-off. This folder is agent-facing, so it goes through the no-prose rule too.

## Files
| File | Covers | Used at stage | Owner | Last reviewed |
|------|--------|--------------|-------|---------------|
| sharpen.md | Restate requests deeper, not bigger | Design | | 2026-12-22 |
| research.md | Research desk: live search, strong model, cross-vendor fact-check, supervised runs | Design, Build | | 2026-12-22 |
| how-well.md | Measurable targets for how well a feature must work | Design, Ship | | 2026-12-22 |
| testing.md | TDD and good test cases at each level | Design, Build | | 2026-12-22 |
| prompts-and-agents.md | Writing prompts and tools; what agents must never do | Build | | 2026-12-22 |
| code-mode.md | Write one script for many tool calls; return only the result | Build | | 2026-12-22 |
| security.md | Secrets, personal data, prompt injection | Design, Build | | 2026-12-22 |
| no-comments.md | No narration in code; the reviewer lists comments | Build | | 2026-12-22 |
| writing.md | Unslop writing rule and its lint | Build | | 2026-12-22 |
| developer-friendly.md | Clone to green in 30 minutes; code slop to reject; checks for it | Design, Build | | |
| user-friendly.md | Main task done unaided; UI slop to reject; accessibility and token checks | Design, Build | | 2026-12-22 |
| prove-it-works.md | Verify against the real thing before calling anything done | Build, Ship | | 2026-12-22 |
| no-prose.md | Agent-facing rules become checks; prose kept only if ablation shows it helps | Build, quarterly | | 2026-12-22 |
| git-and-reviews.md | Branches, commits, pull requests, review checklist | Build | | 2026-12-22 |
| coding-standards/typescript.md | TypeScript: types over casts, boundary validation, exhaustiveness | Build | | |
| coding-standards/ | One file per language or framework, copied from `coding-standards/_template.md` | Build | | |
