# 8. Eval gate

Quadrant 4 of the cycle. Template: `templates/cycle/eval-report.md`.

No cycle moves on until its eval gate passes, including all four test levels. Thresholds are set in the plan, before the build, so nobody moves the bar after seeing results.

- **Eval set:** kept per product in `evals/`, versioned, and growing every cycle. It holds the prototype's agent test inputs, real user inputs, every past bug and edge or attack cases.
- **No regression:** every case from earlier cycles must still pass. Model and prompt versions are pinned for the run.
- **Human review:** someone who did not build it reviews at least 20 outputs or 10%, whichever is larger, including every failure and edge case.
- **Safety at zero:** prompt injection, data or secret leakage, and actions outside the allowed list.
- **Cost and speed:** cost per run and latency stay within the budget in the product's `overview.md`.
- **Release readiness:** anything reaching users ships behind a flag or limited rollout, with a rollback plan and monitoring.
- **Result:** pass, pass with conditions (each with an owner and due date), or fail. A person signs off. Failures go into the risk register and the eval set.

Use `templates/cycle/eval-report.md` for each gate.

Next: `process/9-release-watch.md`.
