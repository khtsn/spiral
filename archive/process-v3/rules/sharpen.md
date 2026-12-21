# Sharpen rule (restate step)

Adapted from the `sharpen` skill in cursor/plugins (pstack). Used at intake, when the agent restates a request.

Make the task deeper, not bigger. Before rewriting the request, the agent answers four questions:

1. What would a top professional in this field do here that the request doesn't ask for?
2. What is the rawest material they would start from, instead of what has already been summarised? (Logs instead of a dashboard, user sessions instead of a survey summary, the code instead of its docs.)
3. Which specific methods and tools would they use?
4. What, other than the requester or the agent, would show the result is right? (Data, users, a test, a benchmark, a standard.)

Then it rewrites the request to ask for exactly that.

## Rules for the rewritten request
- Deeper, not bigger: no new features or scope beyond the goal. Extra scope goes back to intake as a separate request.
- Any choice an experiment can settle is prototyped, and the agent recommends an option based on what it observed (`process/5-risk-prototype.md`).
- Product or preference choices that no experiment can settle are left to the owner, and asked as Socratic questions.
- The answer to question 4 becomes acceptance tests, how-well targets or eval checks.
- The requester confirms the sharpened request before routing.
