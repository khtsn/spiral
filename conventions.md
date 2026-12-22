# Conventions

These keep the workspace readable across many products and many years. Where a convention can be checked by a script, it should be (no-prose rule).

## Product slugs and codes
- Each product or project has a slug: lowercase words joined by hyphens, never renamed (for example `customer-portal`). The folder is `products/<slug>/`.
- Each product also has a short code of 2 to 5 capital letters, unique across the portfolio (for example `CP`). It is listed in `portfolio.md` and never reused, even after archiving.

## IDs
| Thing | Format | Example |
|-------|--------|---------|
| Prototype | `<CODE>-P-<number>` | `CP-P-004` |
| Item (backlog item) | `<CODE>-<number>` | `CP-118` |
| Deploy | `D<number>`, per product | `D12` |
| Incident | `<CODE>-INC-<number>` | `CP-INC-003` |
| Risk | `<CODE>-R<number>`, or `SH-R<number>` for shared risks | `CP-R009` |
| Decision | `<CODE>-D<number>`, or `SH-D<number>` | `SH-D031` |
| Eval set version | `v<number>` | `v4` |

Numbers only go up and are never reused. Use the item ID in branch names, commit messages and PR titles so code links back to the process.

## File and folder names
- Prototype: `products/<slug>/prototypes/<YYYY-MM-DD>-<ID>-<short-name>.md`
- Item: `products/<slug>/items/<YYYY-MM-DD>-<ID>-<short-name>.md`, with its proof files in `products/<slug>/items/<ID>-proof/`.
- Deploys: one table per product, `products/<slug>/deploys.md`.
- From 5.x and read only: intakes (`<CODE>-IN-<number>` in `products/<slug>/intake/`), cycles (`<CODE>-C<number>` folders in `products/<slug>/cycles/`) and fast lane items (`products/<slug>/fast-lane/`). They finish on the 5.2.0 rules in `archive/process-v5/`.
- Incident: `products/<slug>/incidents/<YYYY-MM-DD>-<ID>-<short-name>.md`
- Dates are ISO (`YYYY-MM-DD`) and in Asia/Ho_Chi_Minh time unless a product says otherwise. Names sort by date.
- Short names: lowercase, hyphens, 2 to 5 words.

## Code checkout
- Branch: `<kind>/<ID>-<short-name>`, made by `tools/spiral.py checkout`, for example `fix/CP-118-refund-limit`.
- A prototype's preview branch is `spike/<ID>-<short-name>`, for example `spike/CP-P-004-help-panel`. It is never merged (`process/0-prototype.md`).
- Worktree and scratch paths follow the ID, so one task's code and files are easy to find and remove together (`AGENTS.md`).

## Ownership
- Every product has one owner in `overview.md` and `portfolio.md`.
- Every rule file and template has an owner in `rules/README.md` or this file.
- When an owner leaves, the portfolio review names a new one before the next item.

## Logs stay append-only
Risk registers, decision logs, deploy tables, the bake-off record and lessons learned only gain rows. A change is a new row that points to the old one.

## Archiving
- A finished or dropped product moves whole to `archive/products/<slug>/`; its line in `portfolio.md` is marked archived, not deleted.
- Each year, items and cycles older than two years may move to an `archive/<year>/` folder beside them.
- Old process versions live in `archive/process-v<version>/`.

## Template owners
| Area | Owner | Last reviewed |
|------|-------|---------------|
| process/ | | 2026-12-22 |
| templates/ | | 2026-12-22 |
| shared/ | | 2026-12-22 |
