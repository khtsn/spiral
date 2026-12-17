# 3. Delegate

Each part of the work goes to an agent role or a person, recorded in the intake file's delegation table. A person confirms the route before work starts.

Every delegated part names the agent (Codex or Claude), the model and the effort level, chosen with `process/3-delegate.md`. Pick the cheapest setting that reliably passes the tests. Defaults come from a quarterly bake-off on real backlog items. Effort follows the item's points and ambiguity score. Settings are pinned for the cycle. When an agent fails twice, step up effort, then model, then try the other agent, then send the item back to intake.

## Choosing the agent, model and effort

Every delegated part of the work names three things: the **agent** (Codex or Claude), the **model**, and the **effort** level. Pick the cheapest setting that reliably passes the tests, and step up only when it doesn't.

Model names and effort levels change often. Check them against your current Codex and Claude settings each quarter and update this file.

### 1. Pick the agent: Codex or Claude
Choose by evidence, not habit.

- **Bake-off:** each quarter, or when a new model comes out, run the same 5 to 10 real backlog items through both. Compare: tests passed first time, problems found in review, cost per item, time per item. Record results below.
- **Default per product:** set in each product's `overview.md`, based on the bake-off for that kind of work (language, framework, repo).
- **Independent review:** where possible, the agent that reviews code or runs the eval is from the other vendor than the one that built it, so they don't share the same blind spots.
- **Pin it:** the agent, model and effort used are fixed for a cycle and recorded, so eval results stay comparable.

Record results in `shared/agent-bake-off.md`.

### 2. Pick the model
### Claude
| Model | Use for | Cost |
|-------|---------|------|
| Haiku 5.5 | High-volume simple work: wording, small fixes, test boilerplate, sorting and labelling | Lowest |
| Sonnet 5.5 | Default for build and test agents: features of 3 to 8 points, unit and integration tests | Medium |
| Opus 5.5 | Specs, prototypes, complex changes, code review, eval review, security-sensitive work | Higher |
| Fable 5.2 | The hardest work: architecture, 13-point items, high-ambiguity items, problems other models failed | Highest, uses limits much faster; owner approves |

### Codex
| Model | Use for | Cost |
|-------|---------|------|
| (fill in from your Codex settings) | Simple work | |
| (fill in) | Default build and test | |
| (fill in) | Hardest work | |

### 3. Pick the effort
Higher effort means more thinking before acting: better on hard problems, but slower and more expensive.

| Situation | Effort |
|-----------|--------|
| Fast lane, 1 to 3 points, ambiguity 0 to 3 | Low to medium |
| Full cycle, 5 to 8 points | High |
| 13 points, ambiguity 4 to 6, or touches money, data or security | Extra high |
| Maximum effort | Only with the owner's approval, for a problem that failed at extra high |

Claude Code levels: low, medium, high, xhigh, max. For Codex, map these to its reasoning effort settings.

### Effort units: how agent spend is counted
Agent spend is counted in effort units, not money. Each agent run adds the units for its effort level:

| Effort | Units per run |
|--------|---------------|
| Low | 1 |
| Medium | 2 |
| High | 3 |
| Extra high | 5 |
| Max | 8 |

- Log every run in the cycle file: role, agent, model, effort, units. Step-ups show up as extra units, which is the point.
- Each product sets an effort budget per cycle in its `overview.md`. Going past it needs the owner's yes, recorded in the cycle file.
- The review compares units spent with points estimated. The portfolio shows units per product each week, and the bake-off uses them to compare agents.

### 4. Starting point by role
| Role | Starting model (Claude) | Effort |
|------|-------------------------|--------|
| Intake (restate, questions, ambiguity score) | Sonnet 5.5 | Medium |
| Research (research desk, `rules/research.md`) | Opus 5.5 with live web search; Fable 5.2 for the hardest, with owner approval | Extra high |
| Fact-check | Codex with live web search, strongest model | Highest |
| Spec and acceptance tests | Opus 5.5 | High |
| Prototype | Sonnet 5.5 (Opus 5.5 for agent behaviour tests) | High |
| Build (TDD) | Sonnet 5.5 | Matches the item's points (table 3) |
| Code review | Opus 5.5, other vendor from the builder where possible | High |
| Comment reviewer (verify) | Opus 5.5, other vendor from the builder where possible | High |
| Eval run and report | Sonnet 5.5 for running, Opus 5.5 for judging output quality | High |
| Wording and small fast lane items | Haiku 5.5 | Low |

### 5. Step up when stuck
1. If the agent fails the same task twice (tests still red, or review rejects it), raise the **effort** one level.
2. If it fails again, move up one **model**.
3. If it fails again, try the **other agent** (Codex or Claude).
4. If that fails, stop. The item is probably unclear: send it back to intake and re-score its ambiguity.

Record each step-up in the cycle file, and compare at the review: frequent step-ups mean the defaults are too low for that product.


### 6. Code Mode or direct tool calls
Decide in the brief: can a script do this? If the task needs 3 or more tool calls, loops over results, or moves data between tools, the agent writes one script and returns only the result (`rules/code-mode.md`). Use direct calls for one or two lookups or a step that needs judgment between calls. Record the choice in the cycle file.

Next: `process/4-plan.md`.
