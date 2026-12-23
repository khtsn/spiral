# Nightly audit lane

A scheduled cleanup run for one product. It starts only when a user asks for it. Mindset: research first, then spread out, with one cleanup per area.

## Setting it up
- A user asks for a nightly audit on a product. Copy `templates/nightly-audit.md` to `products/<slug>/nightly/`.
- Run time: 04:00 in the product's time zone unless the user named one. Tell the user the time you picked (`AGENTS.md`, Autonomy). Record it and the areas in scope.
- Agent, model and effort follow `process/agents.md`. The run is supervised: whoever launches it waits until it exits and delivers the report (`rules/research.md`).

## Each night
1. **Research first.** Pull the raw logs, errors, test results and open review findings for the areas in scope, plus security advisories and outdated packages (for example `npm audit`, `npm outdated`, `pip list --outdated`, `govulncheck`, `cargo audit`). Walk the exact path that ran. Reproduce each problem before proposing a fix. Split every finding into know and guess, and into code-true and this-log-true. No fix from a guess.
2. **Pick at most one cleanup per area**, ranked by evidence. A cleanup is one of:
   - a root-cause fix for a reproduced bug,
   - a comment-wall trim (listed by the comment reviewer, removed by the builder, then re-tested; `rules/no-comments.md`),
   - deleting dead code or a duplicate path, reusing the existing one,
   - one package update: a security advisory fix first, then the oldest outdated package. Read its changelog for breaking changes, update only that package, and run the full test suite.
3. **Subtract first.** Reuse or delete before adding. Mirror the existing path; any deviation needs a stated reason.
4. **One small PR per cleanup**, on its own branch. Judge it by diff size and net-new surface: fewer lines and zero migration wins.
5. **Check the churn alarm** (below) before opening anything.
6. **Prove it works** on each PR (`rules/prove-it-works.md`), then stop. Who merges: `process/1-item.md`, Who merges.

## Never in this lane
- New machinery, state, subsystems or migrations.
- Guards, flags or defensive checks that don't fix a root cause.
- A fix for a bug nobody reproduced.
- More than one cleanup in an area per night.
- A major version bump. Open it as its own item (`process/1-item.md`).

## Churn alarm
If an area keeps producing new review findings round after round, stop patching it. File one follow-up item asking for a clean structural model (for example one generation, session or sequence token so "is this stale?" is a single comparison), as its own item at design.

## Morning report
Delivered when the run ends, to the person who asked for the audit. Template section 4 lists what goes in it.
