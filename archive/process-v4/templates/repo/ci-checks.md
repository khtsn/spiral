# CI checks for each repo

The no-prose rule moves checkable rules into these checks. Add them to pre-commit and CI, and make each fail on a deliberate violation before relying on it.

| Check | Enforces | Tool (pick per language) |
|-------|----------|--------------------------|
| Formatter and linter | Coding standards | The language's standard tools |
| Type check | Shapes and contracts | The language's type checker |
| Unit and integration tests | TDD, test levels | The test runner, on every PR |
| Coverage on changed code | At least 80% (or the product's number) | Coverage tool with a diff threshold |
| Test-first check | Tests committed before or with code; approved tests not weakened | Script comparing test and source changes in the PR |
| Suppression check | No new lint or type suppressions without a style-only reason | Search for disable or ignore markers in the diff |
| TypeScript strictness | `rules/coding-standards/typescript.md` compiler and lint settings | tsc with strict settings, typescript-eslint |
| Unslop lint | Writing rule | `tools/unslop_lint.py` on changed text files |
| Design token check | No hard-coded colours, sizes or spacing that have a token | Style linter rule or custom script |
| Dead code and duplicates | `rules/developer-friendly.md`: no unused exports, no copied blocks | knip or ts-prune, vulture; jscpd with a threshold |
| Size and names | Files and functions small; no utils, helpers, misc or common files | max-lines rules; a script that fails on those file names |
| Fresh clone | Clone to a passing test with the README commands as written | A CI job on a clean machine running them |
| Accessibility | `rules/user-friendly.md`: no serious WCAG 2.2 AA violations on changed screens | axe in Playwright tests |
| Screen states | Empty, loading, error and success designed | Screenshots per state attached to the PR; visual regression where available |
| Secret scan | No secrets in code, prompts or tests | A secret scanner |
| Dependency check | Approved dependencies, known vulnerabilities | The language's audit tool |
| Eval run | Eval set thresholds, no regressions | Eval script on PRs that touch prompts, tools or models |
