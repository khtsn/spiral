# Spiral SDLC for agentic work

How we take a request from idea to release with AI agents, across many products, using the Spiral model: short cycles where risk decides what gets built next, and nothing moves on without proof and a person's decision.

Process version: see `CHANGELOG.md`. Naming and IDs: see `conventions.md`.

## The steps
| Step | What happens | Read |
|------|--------------|------|
| 0 Prototype | A new feature request that passes the entry check: build a working prototype at once in a sandbox, a person tries it, keep opens intake | `process/0-prototype.md` |
| 1 Intake | Restate and sharpen the request, ask Socratic questions, score ambiguity | `process/1-intake.md` |
| 2 Route and estimate | Pick the product, score Fibonacci points, choose fast lane, simple lane (the default for features of 5 to 8 points), full cycle or split | `process/2-route-estimate.md` |
| 3 Delegate | Assign agent roles; pick Codex or Claude, model and effort | `process/3-delegate.md` |
| 4 Plan | Objectives, how-well targets, eval thresholds, approved test plan | `process/4-plan.md` |
| 5 Risk and prototype | Rank risks, build a throwaway prototype, debate big decisions | `process/5-risk-prototype.md` |
| 6 Build | Test first across unit, integration, system and acceptance levels | `process/6-build.md` |
| 7 Verify | Comment review, unslop lint, proof from real run output | `process/7-verify.md` |
| 8 Eval gate | All tests, eval set, human review, safety, cost; a person signs off | `process/8-eval-gate.md` |
| 9 Release and watch | Staged rollout behind a flag, numeric rollback triggers, a person says go | `process/9-release-watch.md` |
| 10 Review | Estimates vs actuals, how-well vs real values, effort spent, logs, portfolio | `process/10-review.md` |

New feature requests that pass the entry check (not a bug fix or wording, a clear goal, no money, personal data or security settings) start with step 0; everything else, and every kept prototype, starts at step 1. Small, low-risk items: `process/fast-lane.md`. Features of 5 to 8 points that pass the lane check take the simple lane by default, in five stages instead of steps 3 to 10: `process/simple-lane.md`. Production problems: `process/incident.md`. Trying the process on one product first: `process/pilot.md`. Testing the process itself: `process/process-evals.md`. Scheduled cleanup on request: `process/nightly-audit.md`. Many products at once: `process/portfolio.md`. UI products without a design system: `process/design-system-generation.md`.

## Principles
- Risk drives scope: the riskiest open item decides what the next cycle builds.
- Cycles are 1 to 2 days and end in something people can review.
- No cycle starts without a review decision from the previous one.
- Tests and how-well targets come before code. Proof comes from real run output.
- Rules a machine can check live in code, not prose.
- Agents may do reversible work alone. Only a person merges, ships, spends money or changes security.

## Where things live
```
spiral/
  README.md            this page
  AGENTS.md, CLAUDE.md how agents run this workspace and its helper script
  CHANGELOG.md         process versions and what changed
  conventions.md       names, IDs, dates, archiving, ownership
  tools/spiral.py      creates products, requests, cycles; checks the workspace
  portfolio.md         one line per product, weekly review
  process/             how work moves through each step
  rules/               short rules agents and people follow
  templates/
    prototype.md       one per prototype-first feature request
    intake.md          one per request
    fast-lane.md       one per small item
    simple.md          one per simple lane item (simple-review.md for its code review)
    nightly-audit.md   one per product that asks for a nightly audit
    cycle/             copy the whole folder for each cycle
    product/           copy the whole folder for each new product
    repo/              files to copy into each code repo
  shared/              risks, decisions, evals, debates, bake-offs, lessons across products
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
Open this folder in Claude Code or Codex and say what you want in plain words, for example "add a product called Customer Portal" or "users want to export orders as CSV". The agent follows `AGENTS.md` (Codex) or `CLAUDE.md` (Claude): it picks the step, decides IDs and names, runs `tools/spiral.py`, fills in the files and runs the workspace check. It asks you only for what only you can answer, like the owner. Where a default exists, like the nightly run time, it picks one and tells you.

The script can also be run by hand: `python3 -I tools/spiral.py` with no arguments lists its commands.
