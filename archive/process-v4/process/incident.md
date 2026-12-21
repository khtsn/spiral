# Incident lane

For a problem in production: an outage, wrong data, a security issue, or a bug that harms users now. It skips intake and the cycle because time matters, but not proof or a person's decisions.

## 1. Stop the harm (minutes)
- A person declares the incident and names who leads it. Create the file: `python3 -I tools/spiral.py new-incident <slug> <short-name>`.
- First move: switch the flag off, roll back the last deploy, or turn off the feature. Agents may prepare the command and pull logs; a person runs anything that touches production.
- Tell affected users or teams if the product's overview says so. A person sends it.
- Write the timeline as you go: time, what was seen, what was done.

## 2. Find the cause
- Research first (`rules/research.md`): raw logs, the exact path that ran, know vs guess.
- Reproduce it. Write a failing test at the lowest level that shows it (`rules/testing.md`).

## 3. Fix
- Fix the root cause, not a guard around it (`rules/no-comments.md`). The failing test now passes.
- A fix of 3 points or less, easy to undo, goes through the fast lane. Anything bigger becomes a cycle through intake, and the incident stays open until it ships.
- The fix goes through release and watch like any change (`process/9-release-watch.md`).

## 4. Write-up (within 2 working days)
- Blameless: what happened, why the checks didn't catch it, what changes. No names in the cause.
- The failing case joins the product's eval set.
- Each lesson becomes a check, test, lint or rule (`rules/no-prose.md`), logged in `shared/lessons-learned.md`. A lesson with no change attached isn't finished.
- Add or update the risk in the product's `risk-register.md`.

## Severity
| Level | Meaning | Who is told |
|-------|---------|-------------|
| 1 | Many users blocked, data lost or exposed, money wrong | Owner at once, any hour |
| 2 | A main feature broken for some users | Owner within working hours |
| 3 | Minor, a workaround exists | Next portfolio review |
