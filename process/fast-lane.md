# Fast lane

Bug fixes, clarifying requirements, small tasks and wording changes start at intake, never prototype first (`process/0-prototype.md`), and skip the full cycle and use `templates/fast-lane.md`.

Lane rule: if the change is 3 points or less, easy to undo and reaches no money, data, security setting or many users, it takes the fast lane. Otherwise it goes to the simple lane or a full cycle (`process/2-route-estimate.md`). If fast-lane work turns up anything bigger, stop and open a cycle. A bug in agent output also adds its failing input to the eval set.

Template: `templates/fast-lane.md`. One filled file per item in `products/<product>/fast-lane/`. The fast lane still needs a failing test first, comment review, the unslop lint and proof that the fix works.
