# Agents

Which agent, model and effort each role uses, and how agent spend is counted. Every role takes its class's default; there is no delegate step. The classes are the owner's choice (`shared/decision-log.md`, processes 3.5.0 and 4.2.0), not a bake-off result. Settings are pinned for the item. When an agent fails twice, step up as section 5 says, then send the item back to design.

## Roles
`tools/spiral.py brief <role> <slug> [ID]` prints a role's section below with the facts it needs and full paths, from any folder. There are no other bots. The flow is in `process/1-item.md`.

### Bridge
The agent the owner talks to. Bridge clarifies the request, sends one scout by default (more only when one can't cover the parts), writes the plan with the evidence and a suggestion, and asks the owner only what only the owner can answer. Until the plan is approved everything stays on Bridge's Orca item; then Bridge makes the Spiral item from the approved plan, with the plan, evidence and answers in it, and records the approval in the owner's words.
- Picks the Makers, the attacker and DevOps by the classes below and briefs each with `brief`; logs every run in the effort log.
- May run the commands that move, merge and record items: `new-item`, `advance`, `prove`, `can-merge`, `go`, `can-deploy`, `send-back`, `stop`.
- Asks for the release approval with each waiting item's ID and proved commit, and records a go that names exactly the items the owner named.
- Never decides for the owner: plan approval, release approval, work beyond the plan, going over the budget and the owner's call after round 2 are the owner's words, recorded with who and when.

### Scout
Reads the real code path, data or screen the request is about and reports what it found, with file and line, and what it could not see. It changes nothing. One scout by default.

### Maker
Builds from the approved plan, test first, in its own worktree, slice by slice, and runs `prove` (`process/1-item.md`, Build). The first Maker also runs the compare.
- With two builds, the second Maker works from `brief maker <slug> <ID> second`, in its own clone and on its own branch, from another vendor than the first, and sees nothing of the first build until both finish. Its branch never merges.
- Fixes hits on a later commit. Never lowers a hit from serious, and never writes in the attack section.

### Attacker
The review. Another vendor than the first Maker, in a new session that is not the second Maker's, working only from `brief attacker`: the request, the plan, the criteria, the reference and the commit, never the Maker's notes or the item file.
1. Before opening the diff or the Maker's tests, list your own cases from the request and the running product, and say where they are. Five prompts, each answered or marked doesn't apply with the reason: every state and every role, allowed ones too, not only refused ones; edges such as a filter plus page two, time limits, and real size with a fixed limit on time and queries; each outside call or write failing or late after an earlier step worked (right error, right target, totals still agree); input in every order the owner uses, parts missing, values with two meanings, unfinished input over saved data; the same record counted at two levels, and the old version writing after the new one. Expected results come from the plan, the data or the current behaviour; otherwise it is an owner question.
2. Run your cases, use the UI like a user, compare close up with the reference, and review comments (`rules/no-comments.md`).
3. Each hit comes with a failing test and is serious or minor. Serious: money, data lost or doubled, access or privacy, a wrong result for a real user, or a criterion not met. You set it; nobody lowers it after.
4. For a bug fix, confirm its new test failed on the commit before the fix because of the bug, not an import or a crash.
5. Check what a script sees only the form of: that the compare ran on real inputs and each difference's reason is true, and that no Maker notes reached you, in any form. Say so in your report.
6. Change nothing. Report the commit you reviewed, what you were given, your cases, what you ran and compared, and the hits.

### DevOps
Checks a proved commit is safe to deploy before the release approval: rollback (tried, and how long it takes), backup, the order of steps (schema before code, flags, jobs) and timing. Writes safe or not safe at that commit on the item's Safety check line, then the four, then `; who, when`; not safe sends it back to build. When a deploy carries two or more items, it judges them together at the merged commit and writes the same in the deploy row's own cell. Before each deploy it runs `can-deploy` on the merged commit and deploys only on its yes; after it, it fills Values seen, what was read with the time, each item's values as read at that stage, and the Result: ok, rolled back with the time, or not deployed. It rolls back first when a value is wrong.
- Before each deploy, reads the words a script checks only the form of: the plan approval, the work beyond the plan, the owner's call and the go (who, when, the items named) read as the owner's yes; the attack lines say a new session and cases listed before the diff; the deploy row is as `go` and `can-deploy` wrote it; and the live commit it passes to `can-deploy` is what runs there now. Anything else is not safe.

## Choosing the agent, model and effort

Every delegated part of the work names four things: the **agent** (Codex or Claude), the **model**, the **effort** level and **fast mode** (on or off). Each role belongs to one of the owner's three classes (section 2), and the class sets all four. Fact-check and the eval run have their own settings in section 4.

Model names and effort levels change often. Check them against your current Codex and Claude settings each quarter and update this file.

### 1. Pick the agent: Codex or Claude
Choose by evidence, not habit.

- **Bake-off:** each quarter, or when a new model comes out, run the same 5 to 10 real backlog items through both. Compare: tests passed first time, problems found in review, cost per item, time per item. Record results below.
- **Default per product:** the classes below. A product's `overview.md` names a different setting only with the owner's yes. Bake-off results are evidence the owner can use to change a class.
- **Independent review:** the attacker, the second Maker, the design challenger and the eval runner are from another vendor than the one that built or designed the work, so they don't share the same blind spots. `advance` checks the attacker, the second Maker and the challenger.
- **Pin it:** the agent, model and effort used are fixed for an item and recorded, so eval results stay comparable.

Record results in `shared/agent-bake-off.md`.

### 2. Pick the class
The owner chose three classes. Each runner is agent / model / effort / fast mode.

| Class | Runners | Use for |
|-------|---------|---------|
| Code, prose and judgment | Claude / Opus 5.5 (`claude-opus-5-5`) / xhigh / on | Code, design, prototypes, research, design-system drafts, combining the panel's reports, evals of work Codex built, and anything that needs judgment |
| Trivial mechanical edits | Both on every edit: Claude / Opus 5.5 / high / on, and Codex / `gpt-6.3-astra` / high. One makes the edit, the other checks it | Wording, renames, formatting, items of 1 or 2 points |
| Review and design panel | One runner each: Claude / Fable 5.2 (`claude-fable-5-2`) / high / off; Claude / Opus 5.5 / high / on; Codex / `gpt-6.3-astra` / high | Code review, the design challenge, review of design-system drafts |

- **Fable 5.2:** the owner approved it for the panel only. Any other Fable use needs the owner's approval. Keep fast mode off for Fable: in Claude Code, fast mode on a model that doesn't support it switches the session to Opus.
- **Trivial mechanical edits:** every edit uses both runners. One makes the edit and the other checks it; the owner named no order. Log both runs.
- **Panel reports:** the panel's three runners each report on their own, and any one runner's serious hit blocks. The coordinating agent, on the code, prose and judgment class, combines the three reports into one list without lowering a hit. There is no fourth runner.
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

- Log every run in the item file: role, agent, model (add `fast` when fast mode was on, for example `Opus 5.5 fast`), effort, units. Step-ups show up as extra units, which is the point.
- A product may set an effort budget per item in its `overview.md`. Going past it needs the owner's yes, recorded in the item file.
- Ship compares units spent with points estimated. The portfolio shows units per product each week, and the bake-off uses them to compare agents.

### 4. Class by role
| Role | Class | Notes |
|------|-------|-------|
| Design (study, sharpen, criteria, owner questions) | Code, prose and judgment | |
| Research (research desk, `rules/research.md`) | Code, prose and judgment | Live web search. Fable 5.2 for the hardest questions only with the owner's approval |
| Fact-check (`rules/research.md`) | Its own setting: Codex / `gpt-6.3-astra` / high, with live web search | The owner's setting, outside the three classes |
| Design challenge (`process/1-item.md`, design) | Review and design panel, one runner from another vendor than the designer | 2 rounds at 8+ points or when it can't be undone |
| Prototype | Code, prose and judgment | Includes agent behaviour tests |
| Bridge and scout | Code, prose and judgment | The scout reads only |
| Build (tests first), the Maker | Code, prose and judgment | The second Maker, when two builds are needed, from the other vendor: Codex / `gpt-6.3-astra` / high |
| DevOps safety check | Code, prose and judgment | Reads the commit and the deploy steps |
| Attack, the code review (`process/1-item.md`, build) | Review and design panel: one runner from another vendor than the first Maker; all three only when it can't be undone | First Maker on Claude: Codex / `gpt-6.3-astra` / high. First Maker on Codex: Claude / Opus 5.5 / high / on. A new session, not the second Maker's, with the comment review in it |
| Design-system draft (`process/design-system-generation.md`) | Code, prose and judgment | Reading only |
| Design-system draft review (`process/design-system-generation.md`, step 7) | Review and design panel | Reading only. Reviews the draft before the owner does |
| Eval run and report | The other vendor from the builder | Runs and judges output quality, never seeing the expected answers. Builder on Claude: Codex / `gpt-6.3-astra` / high. Builder on Codex: Claude on the code, prose and judgment class |
| No-prose audit (`rules/no-prose.md`) | Code, prose and judgment | Writes checks and tests on a branch |
| Nightly audit (`process/nightly-audit.md`) | Code, prose and judgment | |
| Wording and items of 1 or 2 points | Trivial mechanical edits | One runner makes the edit, the other checks it |

### 5. Step up when stuck
1. If the agent fails the same task twice (tests still red, or review rejects it), move a trivial mechanical edit to the code, prose and judgment class.
2. If it fails again at xhigh, the next step is max effort or Fable 5.2, and both need the owner's yes.
3. If it fails again, try the **other agent** (Codex or Claude).
4. If that fails, stop. The item is probably unclear: send it back to design.

Record each step-up in the item's effort log, and compare at ship: frequent step-ups mean the defaults are too low for that product.

### 6. Code Mode or direct tool calls
Decide in the brief: can a script do this? If the task needs 3 or more tool calls, loops over results, or moves data between tools, the agent writes one script and returns only the result (`rules/code-mode.md`). Use direct calls for one or two lookups or a step that needs judgment between calls. Record the choice in the item file.
