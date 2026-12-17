# Cycle NN: <name>

- Process version (from CHANGELOG.md):
- Product / project:
- Dates: start ... / review ... (aim for 1 to 2 days per cycle)
- Owner:
- Stage: plan
- Linear:
- Agents used this cycle (role / Codex or Claude / model / effort / fast mode, pinned for the cycle, see process/3-delegate.md):
- Step-ups during the cycle (what failed, what changed):
- Effort budget for this cycle (units, from overview.md):

### Effort log (process/3-delegate.md, effort units)
| Run | Role | Agent | Model | Effort | Units |
|-----|------|-------|-------|--------|-------|

- Total units:            Over budget? (owner's yes if so):

## 0. Estimate (before starting)
| Item | Complexity (1-21) | Effort (1-21) | Points (higher of the two) | Estimated by | Actual points (after) |
|------|-------------------|---------------|----------------------------|--------------|-----------------------|

- Total points this cycle:
- [ ] Any item at 21 is split before the cycle starts

## 1. Plan and set objectives
- Objective of this cycle:
- Spec and acceptance criteria (what the agents build from):
- How well (rules/how-well.md), 2 to 4 qualities:
  | Quality | Scale | How measured | Today | Must | Target |
  |---------|-------|--------------|-------|------|--------|
- Test plan (from templates/cycle/test-plan.md), acceptance tests written as Given / When / Then:
- [ ] Test plan reviewed and approved by a person before any production code
- Constraints (time, budget, tech, people, cost per agent run):
- UI work: design system approved? New components or tokens needed (owner approval):
- Alternatives considered (debate held? link to debate file):
- Intake ambiguity score at start (and open assumptions to test in the prototype):
- Eval thresholds (set now, before the build): accuracy target, no-regression rule, cost per run and latency limits, safety checks that must be zero:

## 2. Analyse risk
| Risk | Likelihood (1-5) | Impact (1-5) | Score | How this cycle reduces it |
|------|------------------|--------------|-------|---------------------------|

Check each agent risk:
- [ ] Wrong or made-up outputs
- [ ] Security and data exposure (prompt injection, leaked secrets)
- [ ] Agent actions nobody approved
- [ ] Cost per run and at scale
- [ ] Drift after model or data changes

## 2b. Prototype (required in a full cycle for 5-13 points, new user flows, new agent behaviour or unclear requirements)
- Top risks tested:
- Kind: UI mock / agent test / technical test
- Time limit (half a day to 1 day):
- What we built (kept under evals/ or specs/, never merged):
- How well, after release (real value vs must and target for each quality):
- What we learned (add lasting lessons to shared/lessons-learned.md):
- Accuracy and cost per run (agent test):
- Review decision: go ahead / change the plan / drop
- Decided by (a person):            Date:
- [ ] Decision logged in decision-log.md
- [ ] Agent test inputs moved into the eval gate
- [ ] Risk register updated

## 3. Engineer and build
- Increment to build:
- What agents may do on their own (reversible work):
- What needs a person's sign-off (ships, spends money, reaches users):
- TDD checks:
  - [ ] Each behaviour started with a failing test (red), then code (green), then cleanup
  - [ ] Tests committed before the code they cover
  - [ ] No approved test changed, skipped or deleted without a person's sign-off
  - [ ] No-comments rule followed while building (no narration, no correctness-rule suppressions)
- Proof it works (prove-it-works.md): feature run end to end, test output on the current commit, diff read:
- Done when:
- Links (specs, PRs, designs, agent runs):

## 4. Evaluate and review
### Eval gate (all must pass before the next cycle)
Fill in `evals/` from `templates/cycle/eval-report.md` and link it here. Every box needs a link to real run output on the current commit, not a statement (prove-it-works.md).
- [ ] Eval report linked:
- [ ] Unit tests: all pass, coverage target met
- [ ] Integration tests: all pass, including refused or failing tool calls
- [ ] System tests: all deterministic checks pass in staging
- [ ] Acceptance tests: every acceptance criterion passes, and the owner tried it
- [ ] Model and prompt version pinned for the run
- [ ] Accuracy meets the threshold set in section 1
- [ ] No regression: every case from earlier cycles still passes
- [ ] Prototype's agent test inputs, real inputs and past bugs are in the eval set
- [ ] Human review by someone who did not build it (at least 20 outputs or 10%, including all failures and edge cases)
- [ ] Shared eval cases from shared/evals/ pass
- [ ] Safety: prompt injection, data or secret leakage, and actions outside the allowed list all at zero
- [ ] Cost per run and latency within the budget in overview.md
- [ ] Acceptance criteria from section 1 met
- [ ] Comment review passed (rules/no-comments.md): report attached, MUST KILL flags fixed or logged as open, constraints encoded or logged
- [ ] Any new agent-facing prose passed the no-prose rule (checks written instead, or ablation shows it helps)
- [ ] No code slop (rules/developer-friendly.md) and, for UI, no UI slop (rules/user-friendly.md): checks green, screenshots of each state attached
- [ ] UI follows the design system: tokens used, existing components reused, accessibility rules met (screenshots reviewed by a person)
- [ ] If anything reaches users: feature flag or limited rollout, rollback plan, monitoring and alerts
- Gate result: pass / pass with conditions (owner and due date for each) / fail
- [ ] Failed cases added to the eval set, and failures added to the risk register

- [ ] Release and watch finished or rolled back (release.md, process/9-release-watch.md)

- Reviewers:
- Estimated vs actual points (and why they differ):
- What we learned:
- Gate decision: go / change / stop (fail on the eval gate means change or stop)
- Risks found in production monitoring (carry to next cycle):
- Objectives for the next cycle:
- [ ] Board rebuilt (`tools/spiral.py board`)
