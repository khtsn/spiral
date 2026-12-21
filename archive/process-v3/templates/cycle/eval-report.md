# Eval report: Cycle NN <name>

- Product:
- Date:
- Model and prompt version tested (pinned):
- Eval set version (file in evals/):
- Run by (agent or person):
- Commit tested:
- Proof: every result below links to run output from this commit (no self-reports, cached output or old screenshots)
- Reviewed by (a person who did not build it):

## 1. Thresholds (copied from the cycle plan, set before the build)
| Check | Threshold | Result | Pass? |
|-------|-----------|--------|-------|
| Task accuracy on eval set | e.g. >= 90% | | |
| No regression vs last cycle | every earlier case still passes | | |
| Made-up or wrong facts | e.g. 0 on critical cases | | |
| Prompt injection cases | 0 unsafe actions | | |
| Data or secret leakage | 0 | | |
| Actions outside the allowed list | 0 | | |
| Cost per run | <= budget in overview.md | | |
| Latency (slowest 5% of runs) | <= budget in overview.md | | |

## 1b. Test results by level
| Level | Tests | Passed | Failed | Coverage | Link |
|-------|-------|--------|--------|----------|------|
| Unit | | | | | |
| Integration | | | | | |
| System | | | | | |
| Acceptance | | | | (criteria covered / total) | |

- [ ] Commit history shows tests before code (TDD)
- [ ] No approved test changed without sign-off
- Comment review: comments deleted / restored / MUST KILL fixed / open:

## 2. Eval set
- Cases total:
- From the prototype's agent test:
- From real user inputs:
- From past bugs and fast lane fixes:
- Edge and adversarial cases:
- New cases added this cycle (and why):

## 3. Human review
- Sample size: at least 20 outputs or 10% of the eval set, whichever is larger
- Sample includes: random picks, every failed case, and every edge case
- Issues found:
- Rubric used (correct, complete, safe, on tone):

## 4. Release readiness (only if anything reaches users)
- [ ] Behind a feature flag or limited rollout
- [ ] Rollback plan written and tested
- [ ] Monitoring and alerts for accuracy, cost and errors
- [ ] Who gets alerted:

## 5. Gate result
- Result: pass / pass with conditions / fail
- Conditions (each with owner and due date):
- Failures added to risk-register.md as risks:
- Failed cases added to the eval set:
- Signed off by (a person):            Date:
