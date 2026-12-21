# 9. Release and watch

After the eval gate passes, before the review. Only for work that reaches users. Template: `templates/cycle/release.md`. Simple lane items ship by their own Ship stage instead (`process/simple-lane.md`).

## Before the first stage
- The change is behind a feature flag or a limited rollout. Turning it off needs no deploy.
- Rollback triggers are written down as numbers, from the how-well targets and the product's monitoring: for example error rate above 1%, p95 latency above the budget, any safety failure, or a drop in the main success measure. Each trigger names its dashboard or alert.
- The rollback has been tried once outside production: switch the flag off, or roll back the deploy, and confirm the old path works.
- A person is named for each stage and says go. Agents never press go.

## Stages
| Stage | Who sees it | Watch for at least | Go to next when |
|-------|-------------|--------------------|-----------------|
| 1 Team | People who build or own the product | 1 day | No trigger fired, team feedback read |
| 2 Small | About 5% of users, or one friendly customer | 1 day | No trigger fired, how-well numbers at or above must |
| 3 Half | About 50% of users | 1 day | Same as stage 2, plus no new support issues tied to the change |
| 4 Everyone | All users | Until the review | Flag removed in a later fast lane item |

A product can skip or shorten stages in its `overview.md`, for example an internal tool with 10 users. A change that touches money, data or security never skips stage 2.

## While it runs
- Check each trigger at least once a day, and after every stage change. Agents can pull the numbers in Code Mode (`rules/code-mode.md`) and report them; a person decides.
- If a trigger fires: switch the flag off or roll back first, then open an incident (`process/incident.md`). Don't debug on live users.
- Log each stage, its date, who said go and the numbers seen in `release.md`.

## Done when
- Everyone has it and no trigger fired for the watch period, or it was rolled back and an incident is open.
- Real how-well values are recorded for the review.

Next: `process/10-review.md`.
