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
| Secret scan | No secrets in code, prompts or tests | A secret scanner |
| Dependency check | Approved dependencies, known vulnerabilities | The language's audit tool |
| Eval run | Eval set thresholds, no regressions | Eval script on PRs that touch prompts, tools or models |
