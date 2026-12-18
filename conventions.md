# Conventions

These keep the workspace readable across many products and many years. Where a convention can be checked by a script, it should be (no-prose rule).

## Product slugs and codes
- Each product or project has a slug: lowercase words joined by hyphens, never renamed (for example `customer-portal`). The folder is `products/<slug>/`.
- Each product also has a short code of 2 to 5 capital letters, unique across the portfolio (for example `CP`). It is listed in `portfolio.md` and never reused, even after archiving.

## IDs
| Thing | Format | Example |
|-------|--------|---------|
| Prototype | `<CODE>-P-<number>` | `CP-P-004` |
| Request (intake) | `<CODE>-IN-<number>` | `CP-IN-042` |
| Backlog item | `<CODE>-<number>` | `CP-118` |
| Cycle | `<CODE>-C<number>` | `CP-C017` |
| Incident | `<CODE>-INC-<number>` | `CP-INC-003` |
| Risk | `<CODE>-R<number>`, or `SH-R<number>` for shared risks | `CP-R009` |
| Decision | `<CODE>-D<number>`, or `SH-D<number>` | `SH-D031` |
| Eval set version | `v<number>` | `v4` |

Numbers only go up and are never reused. Use the item ID in branch names, commit messages and PR titles so code links back to the process.

## File and folder names
- Prototype: `products/<slug>/prototypes/<YYYY-MM-DD>-<ID>-<short-name>.md`
- Intake: `products/<slug>/intake/<YYYY-MM-DD>-<ID>-<short-name>.md`
- Cycle: `products/<slug>/cycles/<YYYY-MM-DD>-<cycle ID>-<short-name>/` (the whole `templates/cycle/` folder)
- Fast lane: `products/<slug>/fast-lane/<YYYY-MM-DD>-<ID>-<short-name>.md`
- Simple lane: `products/<slug>/simple/<YYYY-MM-DD>-<ID>-<short-name>.md`, with its proof files in `products/<slug>/simple/<ID>-proof/`. The ID is a backlog ID.
- Incident: `products/<slug>/incidents/<YYYY-MM-DD>-<ID>-<short-name>.md`
- Dates are ISO (`YYYY-MM-DD`) and in Asia/Ho_Chi_Minh time unless a product says otherwise. Names sort by date.
- Short names: lowercase, hyphens, 2 to 5 words.

## Code checkout
- Branch: `<kind>/<ID>-<short-name>`, made by `tools/spiral.py checkout`, for example `fix/CP-118-refund-limit`.
- A prototype's preview branch is `spike/<ID>-<short-name>`, for example `spike/CP-P-004-help-panel`. It is never merged (`process/0-prototype.md`).
- Worktree and scratch paths follow the ID, so one task's code and files are easy to find and remove together (`AGENTS.md`).

## Linear
- Each product's overview names its Linear team key and project. One Linear issue per prototype, intake, cycle, simple lane item, fast lane item and incident, titled with the item ID.
- The item file holds `- Linear: <issue ID> <url> id=<uuid>`, written only by `linear sync`. The file is the record; Linear is the team's view.

## Ownership
- Every product has one owner in `overview.md` and `portfolio.md`.
- Every rule file and template has an owner in `rules/README.md` or this file.
- When an owner leaves, the portfolio review names a new one before the next cycle.

## Logs stay append-only
Risk registers, decision logs, the debate log, the bake-off record and lessons learned only gain rows. A change is a new row that points to the old one.

## Archiving
- A finished or dropped product moves whole to `archive/products/<slug>/`; its line in `portfolio.md` is marked archived, not deleted.
- Each year, cycles older than two years may move to `products/<slug>/cycles/archive/<year>/`.
- Old process versions live in `archive/process-v<version>/`.

## Template owners
| Area | Owner | Last reviewed |
|------|-------|---------------|
| process/ | | 2026-12-18 |
| templates/ | | 2026-12-18 |
| shared/ | | 2026-12-18 |
