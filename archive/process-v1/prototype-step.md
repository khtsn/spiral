# Prototype step (add to the Spiral guide)

Each full cycle gets a prototype step. It comes after risk analysis and before the real build. Its job is to test the riskiest unknown cheaply, so the build starts from evidence instead of guesses.

## Where it fits in the cycle

1. Plan
2. Risk analysis -> **Prototype** -> prototype review
3. Build
4. Evaluate (eval gate)

During risk analysis, name the top one or two risks for the item. The prototype is the smallest thing that tests them.

## When it is required

| Item | Prototype |
|---|---|
| Fast lane (1-3 points) | Skip |
| Full cycle (5-13 points) | Required |
| Any size with a new user flow, new agent behaviour or an unclear requirement | Required |
| 21 points | Split first, then decide per item |

## Three kinds of prototype

| Kind | Tests | What to produce |
|---|---|---|
| UI mock | Whether the flow makes sense to users | Clickable mock, 3-5 user or stakeholder reactions |
| Agent test | Whether the agent gives right answers at an acceptable cost | Prompt plus 10-20 real inputs, accuracy and cost per run recorded |
| Technical test | An API, data or performance question | A short script or spike, with the result written down |

## Time limit

- Half a day to 1 day.
- No more than about a third of the cycle.
- If it runs over, stop and take it to the prototype review as it stands.

## Throwaway rule

Prototype code is never merged. The build starts clean and uses what the prototype taught you. Keep the prototype in `evals/` or `specs/` for reference, not in the main code.

## Prototype review (exit)

A person decides one of three outcomes and records it in the decision log:

- **Go ahead:** start the build as planned.
- **Change the plan:** update the spec, points or risks, then build.
- **Drop:** stop the item and log why.

Agents may build the prototype alone. Only a person may make the review decision.

## What carries forward

- The agent test's inputs and results become the starting checks for the eval gate.
- Risks the prototype confirmed or ruled out are updated in the risk register.

---

# Addition to the cycle template

```markdown
## Prototype
- Top risks tested:
- Kind: UI mock / Agent test / Technical test
- Time limit: (half day / 1 day)
- What we built:
- What we learned:
- Accuracy / cost per run (agent test):
- Review decision: Go ahead / Change the plan / Drop
- Decided by:            Date:
- Inputs moved to eval gate: Yes / No
```
