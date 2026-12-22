# Running many products

Every product or project gets its own folder under `products/`, with its own items, backlog, risks and evals. Three things sit above them:

- **`portfolio.md`:** one line per product with its open items and their stages, top risk, points in progress and agent cost. `board` keeps it current. Review it weekly.
- **Risk across products:** in the weekly review, the highest risk anywhere decides where people's review time goes first. A risk that affects more than one product (a shared model, API, dataset or agent) goes in `shared/risk-register.md`.
- **Shared evals:** checks that every product must pass, such as prompt injection, data leaks and actions outside the allowed list, live in `shared/evals/` and run in every product's evals.
- **Limits:** review time from people is usually the bottleneck, not agent speed. Keep the number of items waiting on the owner at once within the time they have for them.

Board: `portfolio.md`.
