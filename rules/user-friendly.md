# User-friendly UI

A user should finish the main task on each screen without help, without guessing, and without tripping over decoration. Slop is UI that looks generated: filler, decoration and patterns that don't serve the task.

## How well (set per feature at design, rules/how-well.md)
| Quality | Measured by | Must | Target |
|---------|-------------|------|--------|
| Task success | Share of test users who finish the main task unaided | 80% | 95% |
| Time on task | Median time for the main task, test users | set per feature | set per feature |
| Accessibility | Automated violations (WCAG 2.2 AA) on changed screens | 0 serious | 0 |
| Feedback speed | Time from click to visible response | 200 ms | 100 ms |

## Practices
- The design system first: its tokens and components only (`process/design-system-generation.md`). A new pattern needs the owner's yes.
- One main action per screen, visibly first. Secondary actions look secondary.
- Labels, buttons and messages in plain words the user would say. UI text follows `rules/writing.md`.
- Every error says what happened and what to do next, keeps what the user typed, and points at the field.
- Empty, loading, error and success states are designed for every screen, not left to defaults.
- Forms ask for the fewest fields the task needs, validate as the user goes, and never clear input on error.
- Works by keyboard and screen reader, with visible focus, enough contrast and text that can be resized.
- Same word for the same thing everywhere. Same action in the same place on every screen.
- No dark patterns: no hidden costs, pre-ticked consent, hard-to-find cancel or guilt-worded opt-outs.

## UI slop to reject in review
- Placeholder or filler text: lorem ipsum, "Welcome to our platform", marketing lines inside a working tool.
- Decoration that doesn't help the task: gradients, glows, emoji as icons, cards around everything, a hero section on an internal screen.
- Colours, sizes or spacing hard-coded instead of tokens, and components the design system doesn't have.
- A modal, toast or confirmation where none is needed; a confirmation missing where an action can't be undone.
- Everything centred, everything bold, or several equally loud buttons.
- Icons without labels for actions that aren't universal.

## Checks, not prose (rules/no-prose.md)
- Accessibility: axe (or similar) in the Playwright tests of every changed screen, failing on serious violations.
- Tokens only: a style lint that fails on raw colours and pixel values outside the token files.
- UI text: the unslop lint on string files and components (`templates/repo/tools/unslop_lint.py`).
- Screens: screenshots of changed screens in each state (empty, loading, error, success) attached to the PR, and visual regression tests where the product has them.
- Task success and time on task: measured by the criteria and as expected real values after deploy (`process/1-item.md`), with at least 5 test users for a new flow.
