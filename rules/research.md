# Research desk

Every research or fact-check in the process goes through one desk. Other steps route their research here and get a sourced answer back.

## Who sends work here
| Step | What it asks for |
|------|------------------|
| 1 Intake | Evidence a request is needed; the rawest material and outside proof the sharpen rule asks for; today's values for how-well targets |
| 4 Plan | Constraints, standards, prices and limits of outside services |
| 5 Risk and prototype | Evidence for options and for the debate arena |
| 8 Eval gate | Outside standards and benchmarks to judge results against |
| Any step | Fact-checks of claims in specs, PR descriptions, release notes or user-facing text |

## How research runs
- **Live search only.** Every research or fact-check pass uses web search. Never a pass from the model's memory alone.
- **Strong model only.** Research runs on the research row of `process/3-delegate.md`, with web search.
- **Cross-vendor fact-check.** Claims that a decision depends on are fact-checked by Codex on `gpt-6.3-astra` at effort high with live web search (the fact-check row of `process/3-delegate.md`), so a second vendor checks the first one's work.
- **Sources.** Every claim carries a source link and the date it was checked. Primary sources (official docs, the data itself, the standard) beat summaries. Claims with no source are marked as unverified, never stated as fact.
- **Prove it works.** The person or agent receiving the result opens the key sources before relying on them (`rules/prove-it-works.md`).

## Research bar
- Hold the full picture before answering. Walk the exact path that ran.
- Split know from guess, and code-true from this-log-true. Never merge them.
- Don't answer from memory when a log exists. Pull the raw rows before calling something missing.
- A claim that a call didn't come back owes the clue to why. "No timeout" is not a root cause.
- A cover PR is not the root cause.
- Reproduce first. No fix from a guess.
- Plain English, one idea per sentence.

## Supervised runs
A research run started from the command line is never left unattended. Whoever launches it waits for the process to exit, then delivers the result straight away. No fire-and-forget, and no waiting for someone to ask whether it is done. If someone asks mid-run, answer them, check the run, and keep waiting until it finishes. The same rule applies to every headless agent run in the process.

## Who hears about it
When another agent asked for the research, the result goes back to that agent. The owner hears about it only if they asked for it or must act on it. No status updates to the owner about agent-to-agent work.

## Result format
| Claim | Source (link) | Checked on | Primary or secondary | Fact-check (Codex): agrees / disagrees / not checked |
|-------|---------------|------------|----------------------|-------------------------------------------------------|

- Question asked:
- Answer in one or two sentences:
- What is still uncertain:
- Commands run and their exit status:

Setup: `templates/repo/research-setup.md`.
