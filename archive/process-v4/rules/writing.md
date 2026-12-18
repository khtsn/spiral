# Writing rule (unslop)

 It removes patterns that make writing read as machine-made and hard to act on. Rule numbers match the source so other files can cite them.

## Where it applies
Specs, acceptance criteria, intake restatements, PR descriptions, commit messages, release notes, AGENTS.md and CLAUDE.md, prompts, design-system wording, and any text users see in the product.

## Checked by the lint (no-prose rule)
`templates/repo/tools/unslop_lint.py` checks these in pre-commit and CI. Run it as `python3 -I unslop_lint.py <paths>`. It skips code blocks and inline code.

| Rule | Check |
|------|-------|
| 5 | Vague attributions such as `experts believe` and `studies show` |
| 7 | AI vocabulary: `additionally`, `crucial`, `delve`, `enhance`, `foster`, `landscape`, `pivotal`, `showcase`, `testament`, `underscore`, `vibrant` |
| 8 | `serves as`, `stands as`, `boasts` |
| 9 | `not just X, but Y` |
| 13 | Em dashes, en dashes, spaced hyphens used as dashes |
| 18 | Emoji |
| 19 | Curly quotes |
| 20 | Chatbot phrases such as `I hope this helps` and `Let me know if` |
| 22 | Praise or agreement openers |
| 23 | Filler such as `in order to` and `it is important to note that` |
| 26 | Abstract metaphor nouns: `substrate`, `wedge`, `vector`, `nexus`, `primitive`, `harness`, `scaffolding`, `paradigm`, `ratchet`, `north star`, `flywheel` |
| 31 | `utilize`, `leverage` |

A product can add words to the lists in its own copy of the script. A false positive is fixed in the script, not ignored with a suppression.

## Checked by a person or reviewer agent
These need judgment. Under the no-prose rule they stay here only while blinded ablation shows they improve agent-written text; review that each quarter.

- 3. No trailing `-ing` phrases that add no fact.
- 10. Don't force ideas into threes.
- 11. One name per thing. Repeat it.
- 12. No `from X to Y` unless X and Y sit on a real scale.
- 14. A colon goes before a list or an example, never mid-sentence as a connector.
- 15. Don't bold every proper noun or acronym.
- 16. No bold label and colon that only restates its line.
- 17. Sentence case headings.
- 24. One hedge at most.
- 25. No generic conclusions. State specific plans or facts.
- 27. Say what it does, not how it feels. Name the mechanism or the number.
- 28. One idea per sentence.
- 29. Active voice. Name the actor.
- 30. Cut adverbs or use a stronger verb. Give the number.
- 32. No metaphor, aphorism or personified code where a literal phrase exists.
- 33. Whole sentences with articles and verbs. Spell out arrows and abbreviations.

## When it runs
- Every commit and PR: the lint on changed text files.
- Fast lane wording items and design-system wording: lint plus a person's read against the judgment rules.
- Verify step: the comment reviewer also reviews PR descriptions and changed docs against the judgment rules.

## Never
- Use "Generated with Claude Code" or something like that on the end.
