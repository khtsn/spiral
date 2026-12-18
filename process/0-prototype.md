# 0. Prototype first

The first stage for a new feature request that passes the entry check. An agent builds a working prototype at once, with no points, routing or sign-offs. A person tries it. Only on keep does intake start (`process/1-intake.md`), and the item then routes into the fast lane, the simple lane or a full cycle exactly as any other request (`process/2-route-estimate.md`). Nothing in those lanes' gates is loosened.

This is not the cycle's prototype step (`process/5-risk-prototype.md`), which tests one risk inside a full cycle.

## Entry check
Prototype first is the default for a new feature request when every line is true. If any line is not, the request starts at intake as before.
- A new feature or a change to one, not a bug fix or a wording change. A bug fix starts at intake with a failing test; a wording change (text, labels, tooltips, help text) starts at intake.
- The goal is clear: who it is for and what it should let them do. A request with no clear goal is asked again at intake before any prototype.
- Touches no money, payments or billing.
- Touches no personal data, including anything tied to a named customer or account, such as their orders.
- Touches no security setting.

`tools/spiral.py new-prototype <slug> <short-name> feature clear-goal no-money no-personal-data no-security` makes `products/<slug>/prototypes/<date>-<CODE>-P-<n>-<short-name>.md` from `templates/prototype.md`. Each word confirms one line; the agent passes a word only when that line is true. Leave one out and it refuses and says to start at intake. It ticks the lines in the file, and `advance` and `check` read them again.

## Flow
```
request -> prototype -> tryout -> keep   -> accepted (opens an intake)
                          |  -> change -> back to prototype, same time box
                          |  -> drop   -> dropped, one line why
time box runs out -> back to the owner: drop it, or grant one more time box
```

Stages change only through `advance`:
- **Prototype to tryout:** the request copied word for word, both guards ticked, a sandbox or preview location, fake or copied data, and a time box that has not run out.
- **Tryout:** a person tries it, writes the tryout notes and a decision: keep, change or drop.
- **Keep:** only the product owner named in the product overview can keep. `advance` moves it to accepted and opens an intake with its "From prototype" line, the request and who asked filled in.
- **Change:** `advance` sends it back to the prototype stage with the same time box and clears the decision.
- **Drop:** a person's name and a one-line reason. A prototype can be dropped at the prototype or tryout stage.

Each decision gets a row in the file's decisions table.

## Guards
These are the only prototype rules. Each is a check where a machine can check it.
- **Never deploys.** A sandbox or a preview branch `spike/<ID>-<short-name>` only; never merged to the default branch, never released. `advance` refuses a location that names production, a live system, a release or the default branch. `check` flags a prototype branch merged to the default branch (below).
- **Fake or copied data only.** No production databases, real customer data, real payment keys or production credentials. `advance` refuses unless "Data used" starts with fake or copied, and refuses one that names production or a live system, or real customer, user, payment or personal data ("no real data" is fine). Copied means copied test fixtures or public sample data, never a copy of production.
- **Time box.** A hard limit. Over it, `advance` refuses the tryout, `check` flags it, `board` marks it in the backlog, and `inbox` puts it in front of the owner, who drops it or grants one more time box once with `tools/spiral.py extend <slug> <ID> <owner>`. `extend` records who granted it and the new end, and refuses anyone but the product owner and a second extension.
- **Prototype code is a draft.** In any lane it is rebuilt test first, or covered by tests, before it merges (`process/6-build.md`). In the simple lane its acceptance tests and the other-vendor review on the proved commit cover this.
- **The only path to users runs through a lane.** Keep only opens an intake. Nothing moves from a prototype to a lane stage, release or ship: `advance` stops at accepted, `new-simple` needs a routed intake, and `prove` and `escalate` refuse prototypes.

## What `check` can and cannot see
`check` flags a prototype at the prototype stage past its time box, an unticked entry check line, and a stage outside prototype, tryout, accepted and dropped.

For merges, it reads the product's main clone in `<work>/repos/<slug>` as it is, without fetching. It flags a commit on the default branch whose subject names the prototype's `spike/<ID>` branch (a merge commit) or starts with spike and names the ID (a squash merge of the spike), and a branch named with the ID whose own commits were merged in. A lane commit that only cites the prototype ID, such as one reusing its code, is not flagged. It cannot see merges it has not fetched, a fast-forward or rebase merge with no such subject, a squash merge titled without spike, prototype code copied into another branch, or a clone elsewhere, such as an Orca worktree's repo. With no main clone there, it checks nothing.

## Into a lane
Accepted opens intake as usual: sharpen, ambiguity, points and the owner confirms the route. The prototype is evidence for each step. Routing is unchanged: fast lane at 3 points or less, simple lane for a 5 to 8 point feature with every lane check line ticked and ambiguity 3 or less, full cycle for everything else including 5 to 8 point bug fixes, and 21 points is split.

The prototype branch stays a draft. A feature routed to the simple lane gets its own branch and builds test first; it may reuse prototype code. The tryout notes are the source of its Given / When / Then criteria.

## Defaults the owner may change
Each lives in one place.
| Default | Today | Where |
|---------|-------|-------|
| Time box | 1 working day (Monday to Friday, not public holidays) | `PROTOTYPE_TIME_BOX_DAYS` in `tools/spiral.py` |
| Requests touching money, personal data or security settings start at intake | on | `PROTOTYPE_ENTRY` in `tools/spiral.py` |
| Bug fixes start at intake | on | `PROTOTYPE_ENTRY` in `tools/spiral.py` |
| Who can keep | the product owner only | `PROTOTYPE_KEEP_BY` in `tools/spiral.py` (`owner`, or `anyone` for any named person) |
| Simple lane overlap | kept separate: the lane builds on its own branch, test first | this file, Into a lane |

Next, on keep: `process/1-intake.md`.
