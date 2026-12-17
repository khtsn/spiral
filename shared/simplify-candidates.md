# Simplify candidates

Places where the same rule is written more than once, or prose could become a check. Nothing here is deleted until the pilot shows whether agents need it (`process/pilot.md`) and the no-prose ablation agrees (`rules/no-prose.md`). Keep one home for each rule and link to it from everywhere else.

| Rule | Written in | Proposed single home | Could be a check? |
|------|-----------|----------------------|-------------------|
| Subtract first, reuse before adding, fix root causes | `rules/prompts-and-agents.md`, `rules/no-comments.md`, `process/nightly-audit.md`, `rules/developer-friendly.md` | `rules/developer-friendly.md` | Partly: duplicate-code and dead-code checks in CI |
| What agents must never do alone | `rules/prompts-and-agents.md`, `README.md`, `rules/code-mode.md`, both AGENTS.md files | `rules/prompts-and-agents.md` | Yes: tool permissions in each agent's settings, not prose |
| Prove it works before saying done | `rules/prove-it-works.md`, `process/7-verify.md`, `process/8-eval-gate.md`, repo AGENTS.md | `rules/prove-it-works.md` | Partly: `advance` already refuses a gate without a signed eval report |
| Know vs guess, reproduce first | `rules/research.md`, `process/nightly-audit.md`, `process/incident.md` | `rules/research.md` | No |
| No narration comments | `rules/no-comments.md`, `process/7-verify.md`, repo AGENTS.md | `rules/no-comments.md` | Partly: comment-density lint |
| Design system tokens only | repo AGENTS.md, `rules/user-friendly.md`, `templates/intake.md` | `rules/user-friendly.md` | Yes: token lint in CI |
| Fast lane limits (3 points, easy to undo, no money, data, security or many users) | `process/fast-lane.md`, `templates/intake.md`, `templates/fast-lane.md` | `process/fast-lane.md` | Yes: `advance` refuses a fast lane item without the 3-point tick |
| Simple lane limits (5 to 8 points, the lane check) | `process/simple-lane.md`, `process/2-route-estimate.md`, `templates/intake.md`, `templates/simple.md` | `process/simple-lane.md` | Done in 4.0.0: `new-simple`, `advance` and `check` refuse or flag them |

## Already turned into checks (version 3.3.0)
- Cycle and fast lane stages change only through `advance`, which checks the proof for each step.
- `check` fails on a cycle or fast lane file without a valid stage, an effort log row whose units don't match its effort level, or a malformed Linear line.
- The portfolio status table and backlog open items are built by `board`, not typed.
