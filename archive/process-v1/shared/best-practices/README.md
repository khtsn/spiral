# Best practices

Short, shared rules that people and agents follow across every product. A product's own folder overrides anything here.

## Rules for this folder
- Each file stays under about 2 pages. Delete what is outdated.
- A new or changed practice comes from a cycle review (or an incident) and needs the owner's approval. Log it in shared/decision-log.md.
- Each repo's AGENTS.md and CLAUDE.md link only the files that matter for that repo, so agents don't load everything.
- Review the whole folder once a quarter, together with the agent bake-off. This folder is itself agent-facing, so it goes through the no-prose rule too.

## Files
| File | Covers | Owner | Last reviewed |
|------|--------|-------|---------------|
| coding-standards-template.md | Copy per language or framework (coding-standards-python.md, ...) | | |
| prompts-and-agents.md | Writing prompts, tool rules, what agents must never do | | |
| testing.md | TDD and good test cases at each level | | |
| security.md | Secrets, personal data, prompt injection | | |
| git-and-reviews.md | Branches, commits, pull requests, review checklist | | |
| no-prose-rule.md | Turn agent-facing rules into checks; keep prose only if ablation proves it helps | | |
| no-comments.md | No narration in code; comment reviewer at verify; constraints become checks | | |
| how-well.md | Requirements state how well a feature must work, with measurable targets | | |
| writing.md | Unslop writing rule; tools/unslop_lint.py checks the mechanical parts | | |
| prove-it-works.md | Verify against the real thing before calling anything done | | |
| lessons-learned.md | What worked and what failed, from cycle reviews | | |
