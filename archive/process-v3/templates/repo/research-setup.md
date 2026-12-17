# Research desk setup

Do this once per machine before the first research run, and check it again at the quarterly bake-off. Flags change between versions, so confirm each one with the tool's own help (`claude --help`, `codex exec --help`) and fix this file if they differ.

## Claude Code (research)
- Install Claude Code and sign in before the first run.
- Headless research command:

```
claude -p --model opus --effort xhigh --allowedTools "WebSearch WebFetch" --output-format json "<question, with what to return and the sources required>"
```

- Model, effort and fast mode follow the research row of Spiral's process/3-delegate.md; change this command and the pinned table below when that row changes. `claude --help` (2.1.348) shows no fast mode flag, so note here how headless runs set fast mode once confirmed.
- `-p` runs once and exits. `--model` takes an alias (`opus`, `fable`) or a full model name. `--effort` takes `low`, `medium`, `high`, `xhigh` or `max`. `--allowedTools` lets the named tools run without a prompt.

## Codex (fact-check)
- Install the Codex CLI and sign in before the first run.
- Use the non-interactive mode (`codex exec`) with live web search turned on (`--search` switches web search from cached results to live browsing), the strongest model your Codex account offers, and the highest reasoning effort. Set model and effort through Codex's config or `-c key=value` overrides. Use a read-only sandbox: fact-checking changes no files.
- Record the exact command here once confirmed with `codex exec --help`:

```
codex exec <confirmed flags> "<claims to check, one per line, with their sources>"
```

## Pinned defaults
| Tool | Version | Model | Effort | Web search | Confirmed on |
|------|---------|-------|--------|------------|--------------|
| Claude Code | | opus | xhigh | WebSearch, WebFetch | |
| Codex CLI | | | | live | |
