# Running many products

Every product or project gets its own folder under `products/`, with its own cycles, backlog, risks and evals. Three things sit above them:

- **`portfolio.md`:** one line per product with its current cycle, simple lane items, last gate result, top risk, points in progress and agent cost. Update it at every gate. Review it weekly.
- **Risk across products:** in the weekly review, the highest risk anywhere decides where people's review time goes first. A risk that affects more than one product (a shared model, API, dataset or agent) goes in `shared/risk-register.md`.
- **Shared evals:** checks that every product must pass, such as prompt injection, data leaks and actions outside the allowed list, live in `shared/evals/` and run in every product's eval gate.
- **Limits:** review time from people is usually the bottleneck, not agent speed. Keep the number of full cycles waiting on review at once within the people available to review them.

Board: `portfolio.md`.
