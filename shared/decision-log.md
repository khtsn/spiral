# Decision log (newest first)

| Date | Cycle | Decision (go / change / stop) | Why | Next cycle objective |
|------|-------|-------------------------------|-----|----------------------|
| 2026-12-17 | process 3.4.0 | go: add the owner's Autonomy policy to AGENTS.md, with sign-offs, the never-alone list and the security rules unchanged; the nightly run time defaults to 04:00 (approved by the owner, Khanh) | the owner wants agents to keep going on reversible work without asking and to pause only for irreversible writes | none |
| 2026-12-17 | process 3.3.4 | go: track an empty `products/.keep` so a fresh clone has `products/` (approved by the owner, Khanh) | `check` on CI failed with `process/portfolio.md:3: missing products/` because git does not keep empty folders | none |
| 2026-12-17 | process 3.3.3 | go: `table_rows` keeps the first row of test plan and risk register tables (approved by the owner, Khanh) | `advance` let a cycle past build with its first test case still red, and `board` missed the first risk | none |
| 2026-12-17 | process 3.3.2 | go: `board` and `linear sync` write paths with forward slashes (approved by the owner, Khanh) | `board` run on Windows wrote backslash paths into backlogs, and `check` on Linux CI failed on them | none |
| 2026-12-17 | process 3.3.1 | go: tests skip `.keep` when picking a created file (approved by the owner, Khanh) | 4 tests in `tools/test_spiral.py` failed on Windows because they opened the `.keep` placeholder | none |
