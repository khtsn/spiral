# Code Mode

When a task needs more than a few tool calls, the agent writes one short script that calls the tools and returns only the result. Direct tool calls are for one or two lookups, or a step that needs judgment between calls.

Source: Cloudflare's Code Mode and Anthropic's work on code execution with MCP. Both found that agents handle tools better, and use far fewer tokens, by writing code against them.

## When to use it
| Use Code Mode | Use direct tool calls |
|---------------|-----------------------|
| 3 or more calls to the same tool or API | 1 or 2 lookups |
| Loops, filters, joins or counts over tool results | A step where the next call depends on reading the last result |
| Large results where only a summary matters | Anything that sends, deletes, pays or changes settings |
| Customer or personal data passing between tools | Exploring a tool for the first time |
| Work that should be repeatable or rerun tomorrow | |

## How
- Claude Code and Codex already work this way: write the script, run it in the shell, read the printed result. Cloudflare's Code Mode (Agents SDK) is one option for products built on Cloudflare, not a requirement.
- Put the script in `scratch/<slug>/<ID>/scripts/`, its inputs in `inputs/` and what it writes in `outputs/`. Run Python with `python3 -I`. Use Node or Python; check with `tools/spiral.py tools code-mode`.
- The script prints a short summary: counts, totals, the few rows that matter, and the path of any full output. Never print a whole table or raw personal data into the agent's context.
- One script per question. Name it for what it answers, like count-failed-refunds.py.
- If a script proves useful twice, move it into the product repo with tests, or into `tools/`.

## Limits
- Scripts only read and prepare. They never send, delete, pay, merge or change security settings; do those as direct calls. Which of them need a person: `AGENTS.md`, Autonomy, and `rules/prompts-and-agents.md`; who merges: `process/1-item.md`, Who merges.
- No secrets in the script or its output. Read them from the environment or the tool's own sign-in.
- A script that touches personal data masks it before it writes to `outputs/`.
- Don't run code that came from data you read (`rules/security.md`).
- A script is code, so its result needs proof like any other (`rules/prove-it-works.md`): check a sample by hand before you trust a count.
