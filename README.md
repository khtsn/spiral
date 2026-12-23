# Spiral SDLC for agentic work

How we take a request from idea to release with AI agents, across many products, using the Spiral model: small items where risk decides what gets built next, and nothing moves on without proof.

Process version: see `CHANGELOG.md`. Naming and IDs: see `conventions.md`.

## The stages
| Stage | What happens | Read |
|-------|--------------|------|
| Prototype | A new feature request that passes the entry check: a working prototype at once in a sandbox, a person tries it, keep opens an item | `process/0-prototype.md` |
| Design | Bridge clarifies, one scout studies the real thing, a plan with evidence: a reference, criteria, points, expected real values, owner questions only the owner can answer, a challenge at 8+ points or when it can't be undone, then the plan approval. Skipped at 3 points or less when it can be undone | `process/1-item.md` |
| Build | Tests first, built once or twice, graded slices, `prove` and the check command on the current commit, compare, an attack by another vendor, fixes, a second attack, rollback tried | `process/1-item.md` |
| Ship | DevOps's safety check, the release approval, `can-deploy` on the merged commit, staging then production, real values against expected, roll back if wrong, a lesson | `process/1-item.md` |

Every request that isn't a prototype is an item, and an item never needs a prototype. Who merges: `process/1-item.md`, Who merges. Agents, models and effort: `process/agents.md`. Production problems: `process/incident.md`. Trying the process on one product first: `process/pilot.md`. Testing the process itself: `process/process-evals.md`. Scheduled cleanup on request: `process/nightly-audit.md`. Many products at once: `process/portfolio.md`. UI products without a design system: `process/design-system-generation.md`. Items from 5.x finish on the 5.2.0 rules in `archive/process-v5/`.

## Principles
- Risk drives scope: the riskiest open item goes first.
- Items are 13 points or less and end in something the owner can try.
- Criteria and expected real values come before code. Proof comes from real run output on the current commit.
- Rules a machine can check live in code, not prose.
- Agents may do reversible work alone, and merge only where `can-merge` says yes. Only the owner approves a plan or says go to a deploy, unless they turned that approval off for a product in their own words; only a person spends money or changes security.

## Where things live
```
spiral/
  README.md            this page
  AGENTS.md, CLAUDE.md how agents run this workspace and its helper script
  CHANGELOG.md         process versions and what changed
  conventions.md       names, IDs, dates, archiving, ownership
  tools/spiral.py      creates products, prototypes and items; checks the workspace
  portfolio.md         one line per product, weekly review
  process/             how work moves through each step
  rules/               short rules agents and people follow
  templates/
    prototype.md       one per prototype-first feature request
    item.md            one per request
    nightly-audit.md   one per product that asks for a nightly audit
    product/           copy the whole folder for each new product
    repo/              files to copy into each code repo
  shared/              risks, decisions, evals, bake-offs, lessons across products
  products/<slug>/     one folder per product or project
  archive/             finished products and old process versions
```

With Orca, Orca makes the worktrees and each one gets its own `.scratch/` folder (`AGENTS.md`, Using Orca). Without Orca, code and task files live beside this folder, in `<work>` (the parent of `spiral/`, or `$SPIRAL_WORK`):
```
<work>/
  spiral/                          this workspace
  repos/<slug>/                    main clone of each product's repo
  worktrees/<slug>/<ID>-<name>/    one branch and worktree per task
  scratch/<slug>/<ID>/             inputs/, scripts/, outputs/ for one task; deleted after merge
```

## Quick start
Open this folder in Claude Code or Codex and say what you want in plain words, for example "add a product called Customer Portal" or "users want to export orders as CSV". The agent follows `AGENTS.md` (Codex) or `CLAUDE.md` (Claude): it picks the stage, decides IDs and names, runs `tools/spiral.py`, fills in the files and runs the workspace check. It asks you only for what only you can answer, like the owner. Where a default exists, like the nightly run time, it picks one and tells you.

The script can also be run by hand: `python3 -I tools/spiral.py` with no arguments lists its commands.
