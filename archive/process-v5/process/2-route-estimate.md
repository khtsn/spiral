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
- 5 to 8: the simple lane by default for a feature, when a person ticks every line of its lane check. A bug fix, or any line unticked, takes a full cycle.
- 13: needs a full cycle.
- 21: too big or too unclear. Split it, or run a risk spike first.
- Estimate together where possible (each person picks a number, then talk through the gaps).
- When the intake came from a kept prototype (`process/0-prototype.md`), estimate from what the prototype showed: the parts it needed and the unknowns the tryout found. Its points still count the real build, tests first, not the prototype.
- Record actual points after, and compare in the review to improve future estimates.

## Lanes
Three lanes. Pick the first that fits:

| Lane | Takes | Flow |
|------|-------|------|
| Fast lane | 3 points or less, easy to undo, no money, data, security setting or many users. Bug fixes, clarifying requirements, small tasks and wording | `process/fast-lane.md` |
| Simple lane (the default for features of 5 to 8 points) | Features only: 5 to 8 points, and a person ticks every line of the intake's simple lane check (`templates/intake.md`, section 3a): easy to undo behind a flag or a revert, no money, personal data or security settings, no large user reach, inside one area of the product, a new feature or a change to one, not a bug fix | `process/simple-lane.md` |
| Full cycle | Everything else: over 8 points, any lane check line unticked, or a 5 to 8 point bug fix | `process/3-delegate.md` onwards |

A kept prototype routes here like any other request; nothing in the lanes is loosened for it. 21 points is split first. If fast lane or simple lane work turns up anything bigger, stop and move it up: a fast lane item opens a cycle, a simple lane item runs `escalate`. A bug in agent output also adds its failing input to the eval set.
