# Pilot

Before the process is trusted across products, run it on one real product. The pilot decides what to keep, change or delete; new rules wait until it ends.

## Setup
- Pick one product with real work this week and a person who can sign off. Create it with `new-product` if it isn't there.
- Pick 3 to 5 real requests: at least one item of 3 points or less, one of 5 to 8 points, one that can't be undone, and one new feature request that starts prototype first. Include one on a product with staging, so a staging and a production deploy run under one go.
- Copy `templates/pilot.md` to `products/<slug>/pilot.md`.

## While it runs
- Time each step from the file dates and the stage changes (`advance`). Log the minutes a person spent per step, since people are the bottleneck.
- Each time an agent skipped, misread or argued with a rule, log it: which rule, what happened, and whether a check would have caught it.
- Each time a step felt like paperwork, log it with the reason.
- Run `inbox` and `board` daily; note anything they got wrong.

## At the end (the review)
- For each rule and step: keep, change, turn into a check, or delete. Use the log, not opinions.
- Rules no agent needed and no review missed go to `shared/simplify-candidates.md` as delete candidates, then through the no-prose ablation (`rules/no-prose.md`).
- New process eval cases for every wrong route (`process/process-evals.md`).
- Changes go into `CHANGELOG.md` with the owner's yes.
