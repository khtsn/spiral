# Decision log (newest first)

| Date | Cycle | Decision (go / change / stop) | Why | Next cycle objective |
|------|-------|-------------------------------|-----|----------------------|
| 2026-12-17 | process 3.3.1 | go: tests skip `.keep` when picking a created file (approved by the owner, Khanh) | 4 tests in `tools/test_spiral.py` failed on Windows because they opened the `.keep` placeholder | none |
