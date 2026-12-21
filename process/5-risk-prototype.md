# 5. Risk analysis and prototype

Quadrant 2 of the cycle.

## Risk analysis
Rank the risks in the cycle file and check each agent risk: wrong or made-up outputs, security and data exposure, agent actions nobody approved, cost per run and at scale, drift after model or data changes. Update the product's `risk-register.md`. Risks that affect more than one product go in `shared/risk-register.md`.

## Prototype step (before detailed implementation)
Each full cycle tests its riskiest unknown with a cheap prototype after risk analysis and before the real build, so the build starts from evidence instead of guesses.

- **When it's required:** every full cycle item of 5 to 13 points, and any full cycle item with a new user flow, new agent behaviour or an unclear requirement. Fast lane and simple lane items skip it. Items at 21 are split first.
- **When the item came from a kept prototype** (`process/0-prototype.md`): rank risks only. The prototype and its tryout notes stand in for this step's prototype: name its ID in the cycle file's prototype section. The prototype review below still happens: a person decides go ahead, change the plan or drop, with the prototype as the evidence. Build a new prototype only for a risk the first one did not test.
- **Three kinds:**
  - UI mock: a clickable mock, with 3 to 5 user or stakeholder reactions.
  - Agent test: the prompt run on 10 to 20 real inputs, with accuracy and cost per run recorded.
  - Technical test: a short script or spike that answers an API, data or performance question.
- **Time limit:** half a day to 1 day, and no more than about a third of the cycle. If it runs over, stop and take it to review as it stands.
- **Throwaway rule:** prototype code is never merged. The build starts clean. Keep the prototype under the product's `specs/` or `evals/` for reference.
- **Prototype review:** a person decides go ahead, change the plan (update spec, points or risks) or drop, and records it in `decision-log.md`. Agents may build the prototype alone; only a person makes this decision.
- **What carries forward:** the agent test's inputs and results become the starting checks for the eval gate, and confirmed or ruled-out risks are updated in `risk-register.md`.

Template: `templates/cycle/prototype.md`.

## Debate arena for big decisions
Evidence for each side comes from the research desk (`rules/research.md`), with sources.

For architecture or tech choices, 13-point items, ambiguity scores of 4 to 6, security-sensitive designs, competing prototypes or eval failures with no clear cause, agents can debate before a person decides (`templates/cycle/debate.md`). Two proposers, ideally one Codex and one Claude, each argue an option with evidence. A third agent judges and writes a one-page memo after at most 2 rebuttal rounds. A person decides and logs it. Debates cost about three times the agent runs, so `shared/debate-log.md` tracks whether recommendations hold up, and the arena is narrowed or dropped if it doesn't earn its cost.

Next: `process/6-build.md`.
