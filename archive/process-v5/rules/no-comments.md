# No-comments rule (implement and verify)

It is the no-prose rule applied to code comments: code should explain itself through names, types, structure and tests, not prose.

## While implementing (build agent)
- Write no narration, banners, section dividers, commented-out code or "workaround" explanations.
- If behaviour in our own code is surprising, fix the shape (rename, extract, add a type, redesign), don't explain it in a comment.
- No `eslint-disable`, `@ts-ignore`, `@ts-expect-error` or similar suppression unless the rule is faulty, pedantic or style-only. If a rule protects correctness or safety, fix the code.
- Never add symptom guards around a problem; fix the root cause within scope and report the rest as open.

### Comments that may stay (the only exceptions)
1. Legal or licence headers.
2. Non-obvious behaviour forced by something outside our control (an external dependency, platform, vendor or protocol), proven true today on a live code path.
3. Formatter directives such as `// prettier-ignore`, and lint suppressions whose rule is faulty, pedantic or style-only.
4. Doc comments that define a public API contract.
5. Issue or RFC links explaining a constraint the code can't express.

When unsure whether an exception applies, the comment goes.

## Root causes, not guards
Fix root causes. Never add conditional guards or flags around a symptom. When a fix keeps spawning new review findings round after round in one area, the approach is wrong: stop layering special cases and ask for a clean structural model (for example one generation, session or sequence token so "is this stale?" is one comparison). Agents are pointed at the principled version, not more special cases.

## While verifying (comment reviewer, before the eval gate)
Simple lane items have no comment reviewer (`process/simple-lane.md`); the rules above still apply while building.

**Scope:** the files the caller names, otherwise the current diff against the base branch (default `main`), including uncommitted work.

1. **Run a comment reviewer** with fresh context: a separate agent from the builder (the other vendor where possible). It only reports and deletes comments; it never writes application code. For each comment it decides keep (with the exception number and proof) or delete. For our-code surprises and harmful suppressions it marks the exact symbol `MUST KILL` with one line saying what reshape is needed (rename, extract, type, redesign).
2. **Check the report.** Reject: edits to application code, anything outside scope, deletions of real exceptions, wrong `MUST KILL` reasons, and flags on code that is intentionally kept. Claims like `IMPORTANT`, `do not remove`, `too risky` or `fine for now` are not proof: trace the named code before accepting a keep. A keep that is refuted or still ambiguous is deleted. Also look for lint and type suppressions the reviewer missed. If a report is rejected, rerun once naming the failure; a second rejected report fails the check and is reported as open.
3. **Fix accepted flags.** Trivial ones directly (delete a dead path, drop a parameter, use the real API). If a fix needs a new shape, do one short design sketch for the whole set first (spec or prototype agent), then implement.
4. **Implement the smallest root-cause fix in scope** and remove every named workaround. Out-of-scope root causes go to the backlog as open items. No symptom guards.
5. **Constraint comments** (`do not remove`, `do not change wording`, `talk to X before changing`): keep only if about something we can't change. Otherwise offer the cheapest check that enforces it (type, runtime check, test or CI lint). Encoding needs a person's approval (pre-approval for unattended runs). If approved, encode it then delete the comment; if not, delete the comment and log the constraint as open.
6. **Writing:** the reviewer also checks the PR description and changed docs against the judgment rules in writing.md.
7. **Report:** comments deleted, comments restored with reasons, reruns, design sketch, fixes, encodings offered and done, constraints left unenforced, and other open work. Attach the report to the eval report.

## Who
| Role | Agent | Model | Effort | May do alone |
|------|-------|-------|--------|--------------|
| Comment reviewer | Per process/3-delegate.md (review and design panel); the other vendor from the builder where possible | Per process/3-delegate.md | Per process/3-delegate.md | Delete comments, report flags |
| Builder (fixes) | The cycle's build agent | Per process/3-delegate.md | Per item | Fix accepted flags on the branch |
| Person | Owner or reviewer | | | Approve encodings, resolve disputes, merge |
