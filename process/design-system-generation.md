# Generating a design system from existing code

Use when a product has UI but no `design-system.md`. Intake asks the owner first:
"This product has no design system file. Should I generate one from the current code?"

## Who and how
- Agents: drafting follows the design-system draft row in `process/3-delegate.md` (code, prose and judgment); reviewing the draft follows the design-system draft review row (review and design panel). Reading only: they change no product code.
- Output: `products/<name>/design-system.md` filled in from the code, plus `templates/repo/AGENTS.md` for the repo.

## Steps
1. **Find the sources:** theme files, CSS variables, Tailwind or styled-system config, component library folder, Storybook, icon set, i18n files.
2. **Pull tokens:** colours, fonts, spacing, radius, shadows, breakpoints, motion. Name where each is defined.
3. **List components:** every shared UI component with its path, variants and where it's used most.
4. **Spot patterns:** how forms, tables, empty states, errors and loading are done today. Take the most common way as the draft standard.
5. **Flag inconsistencies:** hard-coded values that duplicate a token, two components doing the same job, colours used only once. List them in section 9.
6. **Check accessibility basics:** contrast of the main colour pairs, focus styles, form labels.
7. **Draft, then review:** the review and design panel reads the draft first, and the coordinating agent combines the three reports into one list of findings for the owner. Then the owner (and a designer, if there is one) reviews the draft and decides each inconsistency. Until approved, the file is marked "Draft, not yet approved" and agents treat it as guidance, not rules.

## Done when
- [ ] Every token in the code is listed or flagged
- [ ] Every shared component is listed
- [ ] Inconsistencies each have a decision
- [ ] Owner approved; "Draft" mark removed
- [ ] `AGENTS.md` and `CLAUDE.md` in the repo point to it
