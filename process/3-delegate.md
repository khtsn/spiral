# 3. Delegate

Each part of the work goes to an agent role or a person, recorded in the intake file's delegation table. A person confirms the route before work starts.

Every delegated part names the agent (Codex or Claude), the model, the effort level and fast mode, from the role's class below. Prototypes (`process/0-prototype.md`) skip this step: the prototype role's class builds them. Simple lane items skip it too: the build uses the default for its class, and one effort log per item counts against the simple lane budget (`process/simple-lane.md`). The classes are the owner's choice (`shared/decision-log.md`, processes 3.5.0 and 4.2.0), not a bake-off result. Settings are pinned for the cycle. When an agent fails twice, step up as section 5 says, then send the item back to intake.

## Choosing the agent, model and effort

Every delegated part of the work names four things: the **agent** (Codex or Claude), the **model**, the **effort** level and **fast mode** (on or off). Each role belongs to one of the owner's three classes (section 2), and the class sets all four. Fact-check and the eval run have their own settings in section 4.

Model names and effort levels change often. Check them against your current Codex and Claude settings each quarter and update this file.

### 1. Pick the agent: Codex or Claude
Choose by evidence, not habit.

- **Bake-off:** each quarter, or when a new model comes out, run the same 5 to 10 real backlog items through both. Compare: tests passed first time, problems found in review, cost per item, time per item. Record results below.
- **Default per product:** the classes below. A product's `overview.md` names a different setting only with the owner's yes. Bake-off results are evidence the owner can use to change a class.
- **Independent review:** the agent that runs and judges the eval is from the other vendor than the one that built the work (section 4, eval row). Where possible, the agent that reviews code is too, so they don't share the same blind spots.
- **Pin it:** the agent, model and effort used are fixed for a cycle and recorded, so eval results stay comparable.

Record results in `shared/agent-bake-off.md`.

### 2. Pick the class
The owner chose three classes. Each runner is agent / model / effort / fast mode.

| Class | Runners | Use for |
|-------|---------|---------|
| Code, prose and judgment | Claude / Opus 5.5 (`claude-opus-5-5`) / xhigh / on | Code, specs, prototypes, research, intake, design-system drafts, combining the panel's reports, evals of work Codex built, and anything that needs judgment |
| Trivial mechanical edits | Both on every edit: Claude / Opus 5.5 / high / on, and Codex / `gpt-6.3-astra` / high. One makes the edit, the other checks it | Wording, renames, formatting, small fast lane items |
| Review and design panel | One runner each: Claude / Fable 5.2 (`claude-fable-5-2`) / high / off; Claude / Opus 5.5 / high / on; Codex / `gpt-6.3-astra` / high | Code review, comment review, debate, review of design-system drafts |

- **Fable 5.2:** the owner approved it for the panel only. Any other Fable use needs the owner's approval. Keep fast mode off for Fable: in Claude Code, fast mode on a model that doesn't support it switches the session to Opus.
- **Trivial mechanical edits:** every edit uses both runners. One makes the edit and the other checks it; the owner named no order. Log both runs.
- **Panel reports:** the panel's three runners each report on their own. The coordinating agent, on the code, prose and judgment class, combines the three reports into one verdict. There is no fourth runner. A debate keeps the roles in `templates/cycle/debate.md`.
- **Fast mode in Claude Code:** in an interactive session, turn it on or off with `/fast`. `claude --help` (2.1.348) has no fast mode flag, so a headless `claude -p` run of a class that calls for fast runs at effort high without fast (`--effort high`), and is logged that way: for example `Opus 5.5`, high, 3 units.
- **Codex:** effort high in every class and role it runs in. Pick the model with `codex exec -m gpt-6.3-astra` and the effort with `-c model_reasoning_effort=high`, or set `model = "gpt-6.3-astra"` and `model_reasoning_effort = "high"` in Codex's `config.toml`. Fast mode is a Claude Code setting; Codex runners name none.

### 3. Effort
Effort comes with the class; it no longer follows the item's points. Max effort only with the owner's approval, for a problem that failed at xhigh.

Claude Code levels: low, medium, high, xhigh, max. Codex runs at its reasoning effort high, logged as high (3 units).

### Effort units: how agent spend is counted
Agent spend is counted in effort units, not money. Each agent run adds the units for its effort level:

| Effort | Units per run |
|--------|---------------|
| Low | 1 |
| Medium | 2 |
| High | 3 |
| Extra high | 5 |
| Max | 8 |

- Log every run in the cycle file: role, agent, model (add `fast` when fast mode was on, for example `Opus 5.5 fast`), effort, units. Step-ups show up as extra units, which is the point.
- Each product sets an effort budget per cycle in its `overview.md`. Going past it needs the owner's yes, recorded in the cycle file.
- The review compares units spent with points estimated. The portfolio shows units per product each week, and the bake-off uses them to compare agents.

### 4. Class by role
| Role | Class | Notes |
|------|-------|-------|
| Intake (restate, questions, ambiguity score) | Code, prose and judgment | |
| Research (research desk, `rules/research.md`) | Code, prose and judgment | Live web search. Fable 5.2 for the hardest questions only with the owner's approval |
| Fact-check (`rules/research.md`) | Its own setting: Codex / `gpt-6.3-astra` / high, with live web search | The owner's setting, outside the three classes |
| Spec and acceptance tests | Code, prose and judgment | |
| Prototype | Code, prose and judgment | Includes agent behaviour tests |
| Build (TDD) | Code, prose and judgment | |
| Code review | Review and design panel | |
| Simple lane code review (`process/simple-lane.md`, prove stage) | Review and design panel, one runner only, from the other vendor than the builder | Builder on Claude: Codex / `gpt-6.3-astra` / high. Builder on Codex: Claude / Opus 5.5 / high / on. One review, not a panel or a debate |
| Comment reviewer (verify) | Review and design panel | |
| Debate (`templates/cycle/debate.md`) | Review and design panel | |
| Design-system draft (`process/design-system-generation.md`) | Code, prose and judgment | Reading only |
| Design-system draft review (`process/design-system-generation.md`, step 7) | Review and design panel | Reading only. Reviews the draft before the owner does |
| Eval run and report | The other vendor from the builder | Runs and judges output quality. Builder on Claude: Codex / `gpt-6.3-astra` / high. Builder on Codex: Claude on the code, prose and judgment class |
| No-prose audit (`rules/no-prose.md`) | Code, prose and judgment | Writes checks and tests on a branch |
| Nightly audit (`process/nightly-audit.md`) | Code, prose and judgment | |
| Wording and small fast lane items | Trivial mechanical edits | One runner makes the edit, the other checks it |

### 5. Step up when stuck
1. If the agent fails the same task twice (tests still red, or review rejects it), move a trivial mechanical edit to the code, prose and judgment class.
2. If it fails again at xhigh, the next step is max effort or Fable 5.2, and both need the owner's yes.
3. If it fails again, try the **other agent** (Codex or Claude).
4. If that fails, stop. The item is probably unclear: send it back to intake and re-score its ambiguity.

Record each step-up in the cycle file, and compare at the review: frequent step-ups mean the defaults are too low for that product.


### 6. Code Mode or direct tool calls
Decide in the brief: can a script do this? If the task needs 3 or more tool calls, loops over results, or moves data between tools, the agent writes one script and returns only the result (`rules/code-mode.md`). Use direct calls for one or two lookups or a step that needs judgment between calls. Record the choice in the cycle file.

Next: `process/4-plan.md`.
