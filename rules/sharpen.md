# Sharpen rule (restate step)

Adapted from the `sharpen` skill in cursor/plugins (pstack). Used at design, after the agent studied the real thing (`process/1-item.md`).

Make the task deeper, not bigger. Before rewriting the request, the agent answers four questions:

1. What would a top professional in this field do here that the request doesn't ask for?
2. What is the rawest material they would start from, instead of what has already been summarised? (Logs instead of a dashboard, user sessions instead of a survey summary, the code instead of its docs.)
3. Which specific methods and tools would they use?
4. What, other than the requester or the agent, would show the result is right? (Data, users, a test, a benchmark, a standard.)

Then it rewrites the request to ask for exactly that.

## Rules for the rewritten request
- Deeper, not bigger: no new features or scope beyond the goal. Extra scope becomes a separate item.
- Any choice an experiment can settle is tried in a thin rough version or a prototype, and the agent recommends an option based on what it observed.
- Product or preference choices that no experiment can settle are left to the owner, as owner questions.
- The answer to question 4 becomes criteria, expected real values or eval checks, and the reference to compare with.
- The sharpened request and the plan go to the owner for the plan approval (`process/1-item.md`, Plan approval switch).
