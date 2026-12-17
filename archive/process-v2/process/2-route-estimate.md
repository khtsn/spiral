# 2. Route and estimate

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

## Lanes
Bug fixes, clarifying requirements, small tasks and wording changes skip the full cycle and use `templates/fast-lane.md`.

Lane rule: if the change is 3 points or less, easy to undo and reaches no money, data, security setting or many users, it takes the fast lane. Otherwise it gets a full cycle. If fast-lane work turns up anything bigger, stop and open a cycle. A bug in agent output also adds its failing input to the eval set.

Fast lane flow: `process/fast-lane.md`. Next for full cycles: `process/3-delegate.md`.
