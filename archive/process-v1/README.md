# Spiral workspace

This workspace runs product work as a Spiral SDLC (Boehm). Every piece of work moves through repeated cycles. Each cycle passes the same four quadrants, and each cycle ends at a review gate before the next one starts.

## Intake: every request starts here
Before a request reaches any backlog, an agent takes it through `templates/intake-template.md`:

1. **Restate** it in one or two plain sentences and get the requester's "yes, that's it".
2. **Ask Socratic questions** about the goal, assumptions, evidence, alternatives, consequences and priority. Ask only the 2 to 4 whose answers would change the route or the scope.
3. **Score ambiguity** after each round: seven parts (goal, done, scope, route, consequences, constraints, priority), each 0 clear, 1 partly clear, 2 unknown, for a total of 0 to 14. Proceed at 0 to 3. At 4 to 6, go to a full cycle only and test the open points as assumptions in the prototype. At 7 or more, ask another round. A 2 on goal, done or consequences always means ask again. Fast lane needs 2 or less. After 3 rounds still above 6, the owner decides the open points or a small research item finds the answers.
4. **Route** it: which product or project, what type of item, points, lane (fast lane, full cycle or split), and where it ranks in that backlog. A request that spans products is split into one linked item per product.
5. **Delegate** each part to an agent role (research, spec, prototype, build, eval) or a person, with what each may do alone and what needs sign-off.
6. **Confirm:** the owner approves the route before work starts, and the item is filed in the product's backlog or fast lane.

## Choosing agent, model and effort
Every delegated part names the agent (Codex or Claude), the model and the effort level, chosen with `agent-selection.md`. Pick the cheapest setting that reliably passes the tests. Defaults come from a quarterly bake-off on real backlog items. Effort follows the item's points and ambiguity score. Settings are pinned for the cycle. When an agent fails twice, step up effort, then model, then try the other agent, then send the item back to intake.

## Design system for every product with a UI
Each product with a user interface keeps `design-system.md` in its folder: principles, design tokens, layout, components, patterns, wording, accessibility, and do's and don'ts. Every agent reads it before UI work, uses its tokens and existing components, and stops to ask before inventing anything new. The repo's `AGENTS.md` (Codex) and `CLAUDE.md` (Claude) point to it.

If a product has UI but no design system, intake asks the owner whether to generate one from the current code (`templates/design-system-generation.md`). The agent only reads the code, drafts the file, lists inconsistencies, and the owner approves it before it becomes binding.

## Debate arena for big decisions
For architecture or tech choices, 13-point items, ambiguity scores of 4 to 6, security-sensitive designs, competing prototypes or eval failures with no clear cause, agents can debate before a person decides (`templates/debate-template.md`). Two proposers, ideally one Codex and one Claude, each argue an option with evidence. A third agent judges and writes a one-page memo after at most 2 rebuttal rounds. A person decides and logs it. Debates cost about three times the agent runs, so `shared/debate-log.md` tracks whether recommendations hold up, and the arena is narrowed or dropped if it doesn't earn its cost.

## No-prose rule
Agent-facing text (AGENTS.md, CLAUDE.md, prompts, rule files, design systems, best practices) is audited: enforceable rules become executable code, types, lints or tests, dead text is deleted, and the remaining prose stays only if it proves its value under blinded ablation. Scope defaults to the repository root, or to the directories and files the caller names. Procedure: `shared/best-practices/no-prose-rule.md`. New agent-facing prose passes this before merge, and when an agent breaks a written rule the fix is a check, not more prose.

## No-comments rule (implement and verify)
Code explains itself through names, types, structure and tests. Build agents write no narration, commented-out code or workaround comments, and don't suppress lint or type rules that protect correctness. Before the eval gate, a separate comment reviewer audits the diff, deletes comments outside five exceptions (licence headers, external constraints we can't change, formatter directives, public API docs, issue links) and marks code needing a reshape as `MUST KILL`. The builder fixes root causes, and constraint comments become types, tests or lints with a person's approval. Procedure: `shared/best-practices/no-comments.md`.

## Best practices
Shared rules for people and agents live in `shared/best-practices/`: coding standards per language, prompts and agents, testing, security, git and reviews, and lessons learned. Files stay short, changes come from cycle reviews with the owner's approval, a product's own rules override them, and each repo's AGENTS.md and CLAUDE.md link only the files that matter for that repo.

## Prove-it-works rule
Nothing is called done until it is verified against the real thing: run the feature, read the actual value, inspect the diff. "It compiles", an agent's own report, cached output and old screenshots don't count. When a check fails, suspect the way it was observed before the system. Script checks where possible and keep their output where a person can see it. Procedure: `shared/best-practices/prove-it-works.md`.

## Writing rule (unslop)
Specs, PR descriptions, commits, release notes, prompts, agent instruction files and user-facing text follow `shared/best-practices/writing.md`. The checkable rules (banned words, dashes, curly quotes, emoji, filler, chatbot phrases) run as a lint, `shared/best-practices/tools/unslop_lint.py`, in pre-commit and CI. The judgment rules are checked by a person or the reviewer agent.

## "How well" rule for requirements
When clarifying a requirement or discussing a feature, focus on how well it must work, not only what it does. Each feature names its 2 to 4 most important qualities (outcome, usability, speed, reliability, agent accuracy, cost, security, accessibility, scale) with a measurable scale, how it's measured, today's value, a must and a target. Each target becomes a test or eval check, and the real value is compared with it after release. Procedure: `shared/best-practices/how-well.md`.

## The four quadrants of each cycle
1. **Plan and set objectives**: what this cycle must achieve, constraints, alternatives.
2. **Analyse risk**: list the risks, rank them, and build a short prototype that tests the biggest one (see Prototype step below). A person reviews it before the build starts.
3. **Engineer and build**: build the increment (prototype, spec, code, design) sized to the risk just found.
4. **Evaluate and review**: stakeholders review the increment. Decide go, change, or stop. Plan the next cycle.

## Rules this workspace follows
- Risk drives scope: the riskiest open item decides what the next cycle builds.
- Each cycle is small and ends in something people can review.
- No cycle starts without a review decision from the previous one.
- The risk register and the decision log are updated every cycle.

## Prototype step (before detailed implementation)
Each full cycle tests its riskiest unknown with a cheap prototype after risk analysis and before the real build, so the build starts from evidence instead of guesses.

- **When it's required:** every item of 5 to 13 points, and any item with a new user flow, new agent behaviour or an unclear requirement. Fast lane items skip it. Items at 21 are split first.
- **Three kinds:**
  - UI mock: a clickable mock, with 3 to 5 user or stakeholder reactions.
  - Agent test: the prompt run on 10 to 20 real inputs, with accuracy and cost per run recorded.
  - Technical test: a short script or spike that answers an API, data or performance question.
- **Time limit:** half a day to 1 day, and no more than about a third of the cycle. If it runs over, stop and take it to review as it stands.
- **Throwaway rule:** prototype code is never merged. The build starts clean. Keep the prototype under the product's `specs/` or `evals/` for reference.
- **Prototype review:** a person decides go ahead, change the plan (update spec, points or risks) or drop, and records it in `decision-log.md`. Agents may build the prototype alone; only a person makes this decision.
- **What carries forward:** the agent test's inputs and results become the starting checks for the eval gate, and confirmed or ruled-out risks are updated in `risk-register.md`.

## Fibonacci estimation
Every item gets a points estimate before work starts, on the scale 1, 2, 3, 5, 8, 13, 21. Points measure size as complexity and effort together, not hours. Score both, then take the higher one.

| Points | Complexity | Effort |
|--------|------------|--------|
| 1 | Trivial, one obvious change | Minutes to an hour |
| 2 | Simple, one known place | A few hours |
| 3 | Some logic, few unknowns | About a day |
| 5 | Several parts, some unknowns | Two to three days |
| 8 | Many parts or new tech | About a week |
| 13 | Cross-team or unclear design | More than a week |
| 21 | Too complex or too big to see clearly | Split it |

- 1 to 3: small and well understood. Can take the fast lane.
- 5 to 13: needs a full cycle.
- 21: too big or too unclear. Split it, or run a risk spike first.
- Estimate together where possible (each person picks a number, then talk through the gaps).
- Record actual points after, and compare in the review to improve future estimates.

## Testing and TDD
Tests are written before code. The order is: acceptance tests from the spec during Plan, a person approves them, then the build agent works test first (red, green, refactor) for each behaviour. Use `templates/test-plan-template.md`.

| Level | Checks | Runs |
|-------|--------|------|
| Unit | One function alone: prompt builders, output parsers, tool input checks | Every commit |
| Integration | Agent with its tools, APIs and database, external services mocked | Every pull request |
| System | The whole product end to end in staging, including agent evals | Before the eval gate |
| Acceptance | The spec's acceptance criteria as Given / When / Then, plus the owner trying it | At the eval gate |

Rules for agents: tests are committed before the code they cover, a bug fix starts with a failing test, and no agent may change, skip or delete an approved test to make it pass without a person's sign-off. Deterministic tests must always pass; agent output quality passes on the eval thresholds set in Plan.

## Eval gate
No cycle moves on until its eval gate passes, including all four test levels. Thresholds are set in the plan, before the build, so nobody moves the bar after seeing results.

- **Eval set:** kept per product in `evals/`, versioned, and growing every cycle. It holds the prototype's agent test inputs, real user inputs, every past bug and edge or attack cases.
- **No regression:** every case from earlier cycles must still pass. Model and prompt versions are pinned for the run.
- **Human review:** someone who did not build it reviews at least 20 outputs or 10%, whichever is larger, including every failure and edge case.
- **Safety at zero:** prompt injection, data or secret leakage, and actions outside the allowed list.
- **Cost and speed:** cost per run and latency stay within the budget in the product's `overview.md`.
- **Release readiness:** anything reaching users ships behind a flag or limited rollout, with a rollback plan and monitoring.
- **Result:** pass, pass with conditions (each with an owner and due date), or fail. A person signs off. Failures go into the risk register and the eval set.

Use `templates/eval-report-template.md` for each gate.

## Fast lane for small work
Bug fixes, clarifying requirements, small tasks and wording changes skip the full cycle and use `templates/fast-lane-template.md`.

Lane rule: if the change is 3 points or less, easy to undo and reaches no money, data, security setting or many users, it takes the fast lane. Otherwise it gets a full cycle. If fast-lane work turns up anything bigger, stop and open a cycle. A bug in agent output also adds its failing input to the eval set.

## Running several products and projects
Every product or project gets its own folder under `products/`, with its own cycles, backlog, risks and evals. Three things sit above them:

- **`portfolio.md`:** one line per product with its current cycle, last gate result, top risk, points in progress and agent cost. Update it at every gate. Review it weekly.
- **Risk across products:** in the weekly review, the highest risk anywhere decides where people's review time goes first. A risk that affects more than one product (a shared model, API, dataset or agent) goes in `shared/risk-register.md`.
- **Shared evals:** checks that every product must pass, such as prompt injection, data leaks and actions outside the allowed list, live in `shared/evals/` and run in every product's eval gate.
- **Limits:** review time from people is usually the bottleneck, not agent speed. Keep the number of full cycles waiting on review at once within the people available to review them.

## Layout
```
spiral/
  README.md                 this guide
  portfolio.md              status of every product and project, weekly review
  agent-selection.md        how to pick Codex or Claude, model and effort
  shared/                   risks, decisions and eval cases that span products
    best-practices/         short shared rules for people and agents
    debate-log.md           track record of agent debates
  templates/                master copies, never filled in
    intake-template.md
    debate-template.md
    design-system.md
    design-system-generation.md
    agent-instructions.md
    cycle-template.md
    fast-lane-template.md
    test-plan-template.md
    eval-report-template.md
    overview.md
    backlog.md
    risk-register.md
    decision-log.md
  products/
    _template/              copy this folder to start a new product
    <product-name>/
      overview.md           goal, users, agents, permissions, eval budget
      design-system.md      UI rules agents must follow (products with a UI)
      backlog.md            items with points and lane, highest risk first
      cycles/               one file per cycle
      fast-lane/            one file per small item
      specs/                specs and kept prototypes
      evals/                eval sets and eval reports
      risk-register.md
      decision-log.md
  archive/                  finished or dropped products, moved here whole
```

To start a product or project, copy `products/_template/` to `products/<product-name>/` and fill in `overview.md`.
