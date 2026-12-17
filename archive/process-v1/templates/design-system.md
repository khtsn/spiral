# <Product name>: design system and UI guidelines

Enforce tokens and component use with lint rules and tests wherever possible (no-prose rule); this file keeps only what can't be checked by code.

Every agent doing UI work on this product reads this file first and follows it. A change that breaks a rule here needs the owner's approval, and this file is updated in the same change.

- Owner:
- Last updated:          Source: written by hand / generated from code on <date>, reviewed by <person>
- Code it was generated from (repo, branch, commit):

## 1. Principles
3 to 5 short rules that decide close calls (for example: clarity over decoration, one primary action per screen).

## 2. Design tokens
Use tokens by name. Never hard-code a value that has a token.

| Kind | Token name | Value | Used for | Where defined in code |
|------|------------|-------|----------|-----------------------|
| Colour | | | | |
| Font family / size / weight | | | | |
| Spacing | | | | |
| Radius | | | | |
| Shadow | | | | |
| Breakpoint | | | | |
| Motion | | | | |

## 3. Layout
- Grid and page widths:
- Spacing rhythm:
- Responsive rules (mobile first or desktop first, breakpoints):

## 4. Components
Reuse before you build. A new component needs the owner's approval and an entry here.

| Component | Path in code | Variants | When to use | When not to use |
|-----------|--------------|----------|-------------|-----------------|

## 5. Patterns
How common screens work: forms and validation, tables and lists, empty states, loading, errors, navigation, dialogs, notifications.

## 6. Content and wording
Follow shared/best-practices/writing.md; the unslop lint runs on UI strings.
Tone, capitalisation, product terms, date and number formats, languages and translation rules.

## 7. Accessibility
- Target level (for example WCAG 2.2 AA):
- Colour contrast, keyboard use, focus states, labels for screen readers, motion settings.

## 8. Do and don't
| Do | Don't |
|----|-------|

## 9. Inconsistencies found in the code
Found during generation. Each gets a decision: make it the standard, or fix it later (add to backlog).

| What | Where | Decision |
|------|-------|----------|
