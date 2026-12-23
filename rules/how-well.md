# "How well" rule for requirements and feature discussions

When clarifying a requirement or discussing a feature, the conversation focuses on **how well** the feature must work, not only **what** it does. A feature is not clear until each quality that matters has a measurable target.

## The rule
1. For every feature, name the 2 to 4 qualities that matter most to its users (from the list below).
2. Give each one a measurable target, written in the form below. "Fast", "easy", "accurate" or "secure" without numbers is not a target.
3. Each target becomes a criterion, an eval check or an expected real value (`process/1-item.md`, Design). A target that can't be measured is rewritten or dropped.
4. After the deploy, read the real value and compare it with the target at ship.

## Writing a target
| Quality | Scale (what we measure) | How we measure | Today | Must (minimum to ship) | Target (aim) |
|---------|-------------------------|----------------|-------|------------------------|--------------|
| Example: Speed | Seconds from tap to result, slowest 5% of requests | Monitoring on production | 4.2 s | 3 s | 1.5 s |
| Example: Agent accuracy | % of eval cases answered correctly | Eval set v3, 3 runs each | 78% | 90% | 95% |

## Qualities to consider
- **Outcome:** does it change what users do? (adoption, task completion rate, time saved, conversion)
- **Usability:** steps to finish the task, error rate, first-time success without help
- **Speed:** response time, slowest 5% of requests
- **Reliability:** uptime, error rate, recovery time
- **Accuracy (agent features):** correct answers on the eval set, made-up facts, refusals that shouldn't happen
- **Cost:** cost per run or per user, at expected scale
- **Security and privacy:** data exposed, permissions needed, injection cases passed
- **Accessibility:** WCAG level, keyboard and screen reader support
- **Scale:** users, requests or data size it must handle
- **Maintainability:** time to change, test coverage

## Questions to ask
- How will we know this feature works well, not just that it works?
- What number would make users happy? What number would make them stop using it?
- What is it today? (If unknown, measuring it is the first task.)
- Which quality would we give up first if we had to?
