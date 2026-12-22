# 1. Intake

Every request starts here, before it reaches a backlog, except a new feature request that passes the prototype entry check: that starts prototype first (`process/0-prototype.md`) and comes here only when the product owner keeps it. Template: `templates/intake.md`. One filled file per request in `products/<product>/intake/`.

An intake opened from a kept prototype has its "From prototype" line filled. Start from the prototype file: the request as asked, what was built and the tryout notes are evidence for sharpening, the questions, the ambiguity score and the estimate. Routing is unchanged.


1. **Research first where needed:** evidence, the rawest material and today's values come from the research desk (`rules/research.md`), never from memory.
2. **Restate and sharpen** it (`rules/sharpen.md`): put it in plain sentences, then make it deeper, not bigger. Say what a top professional would do that wasn't asked for, the rawest material they'd start from, the methods and tools they'd use, and what outside evidence would show the result is right. Rewrite the request to ask for that. Choices an experiment can settle go to the prototype, or are already settled by the tryout notes when the request came from one; product or preference choices go to the owner. Get the requester's "yes, that's it" on the sharpened request.
3. **Ask Socratic questions** about the goal, assumptions, evidence, alternatives, consequences and priority. Ask only the 2 to 4 whose answers would change the route or the scope.
4. **Score ambiguity** after each round: seven parts (goal, done, scope, route, consequences, constraints, priority), each 0 clear, 1 partly clear, 2 unknown, for a total of 0 to 14. Proceed at 0 to 3. At 4 to 6, go to a full cycle only and test the open points as assumptions in the prototype. At 7 or more, ask another round. A 2 on goal, done or consequences always means ask again. Fast lane needs 2 or less; the simple lane 3 or less. After 3 rounds still above 6, the owner decides the open points or a small research item finds the answers.
5. **Route** it: which product or project, what type of item, points, lane (fast lane, simple lane, full cycle or split; `process/2-route-estimate.md`), and where it ranks in that backlog. A request that spans products is split into one linked item per product.
6. **Delegate** each part to an agent role (research, spec, prototype, build, eval) or a person, with what each may do alone and what needs sign-off.
7. **Confirm:** the owner approves the route before work starts, and the item is filed in the product's backlog, fast lane or simple lane.

## How-well questions
When clarifying a requirement or discussing a feature, focus on how well it must work, not only what it does. Each feature names its 2 to 4 most important qualities (outcome, usability, speed, reliability, agent accuracy, cost, security, accessibility, scale) with a measurable scale, how it's measured, today's value, a must and a target. Each target becomes a test or eval check, and the real value is compared with it after release. Procedure: `rules/how-well.md`.

## UI requests
Each product with a user interface keeps `design-system.md` in its folder: principles, design tokens, layout, components, patterns, wording, accessibility, and do's and don'ts. Every agent reads it before UI work, uses its tokens and existing components, and stops to ask before inventing anything new. The repo's `AGENTS.md` (Codex) and `CLAUDE.md` (Claude) point to it.

If a product has UI but no design system, intake asks the owner whether to generate one from the current code (`process/design-system-generation.md`). The agent only reads the code, drafts the file, lists inconsistencies, and the owner approves it before it becomes binding.

Next: `process/2-route-estimate.md`.
