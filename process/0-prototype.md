# 0. Prototype first

The first stage for a new feature request that passes the entry check. An agent builds a working prototype at once, with no points or sign-offs. A person tries it. Only on keep does it become an item (`process/1-item.md`), which goes through design, build and ship like any other. Nothing in those stages is loosened.

Building it follows build's study first, thin first slice and show the rough version (`process/1-item.md`, Design and Build).

## Entry check
Prototype first is the default for a new feature request when every line is true. If any line is not, the request starts as an item.
- A new feature or a change to one, not a bug fix or a wording change. A bug fix starts as an item with a failing test; a wording change (text, labels, tooltips, help text) starts as an item.
- The goal is clear: who it is for and what it should let them do. A request with no clear goal starts as an item, where design asks again.
- Touches no money, payments or billing.
- Touches no personal data, including anything tied to a named customer or account, such as their orders.
- Touches no security setting.

`tools/spiral.py new-prototype <slug> <short-name> feature clear-goal no-money no-personal-data no-security` makes `products/<slug>/prototypes/<date>-<CODE>-P-<n>-<short-name>.md` from `templates/prototype.md`. Each word confirms one line; the agent passes a word only when that line is true. Leave one out and it refuses and says to start as an item. It ticks the lines in the file, and `advance` and `check` read them again.

## Flow
```
request -> prototype -> tryout -> keep   -> accepted (opens an item at design)
                          |  -> change -> back to prototype, same time box
                          |  -> drop   -> dropped, one line why
time box runs out -> back to the owner: drop it, or grant one more time box
```

Stages change only through `advance`:
- **Prototype to tryout:** the request copied word for word, both guards ticked, a sandbox or preview location, fake or copied data, and a time box that has not run out.
- **Tryout:** a person tries it, writes the tryout notes and a decision: keep, change or drop.
- **Keep:** only the product owner named in the product overview can keep. `advance` moves it to accepted and opens an item at design with the request, who asked and the tryout notes filled in.
- **Change:** `advance` sends it back to the prototype stage with the same time box and clears the decision.
- **Drop:** a person's name and a one-line reason. A prototype can be dropped at the prototype or tryout stage.

Each decision gets a row in the file's decisions table.

## Guards
These are the only prototype rules. Each is a check where a machine can check it.
- **Never deploys.** A sandbox or a preview branch `spike/<ID>-<short-name>` only; never merged to the default branch, never released. `advance` refuses a location that names production, a live system, a release or the default branch. `check` flags a prototype branch merged to the default branch (below).
- **Fake or copied data only.** No production databases, real customer data, real payment keys or production credentials. `advance` refuses unless "Data used" starts with fake or copied, and refuses one that names production or a live system, or real customer, user, payment or personal data ("no real data" is fine). Copied means copied test fixtures or public sample data, never a copy of production.
- **Time box.** A hard limit. Over it, `advance` refuses the tryout, `check` flags it, `board` marks it in the backlog, and `inbox` puts it in front of the owner, who drops it or grants one more time box once with `tools/spiral.py extend <slug> <ID> <owner>`. `extend` records who granted it and the new end, and refuses anyone but the product owner and a second extension.
- **Prototype code is a draft.** It is rebuilt test first, or covered by tests, before it merges (`process/1-item.md`, Build); the item's proved criteria and the other-vendor review on the proved commit cover this.
- **The only path to users runs through an item.** Keep only opens an item at design. Nothing moves from a prototype to build or ship: `advance` stops at accepted, and `prove`, `can-merge` and `go` refuse prototypes.

## What `check` can and cannot see
`check` flags a prototype at the prototype stage past its time box, an unticked entry check line, and a stage outside prototype, tryout, accepted and dropped.

For merges, it reads the product's main clone in `<work>/repos/<slug>` as it is, without fetching. It flags a commit on the default branch whose subject names the prototype's `spike/<ID>` branch (a merge commit) or starts with spike and names the ID (a squash merge of the spike), and a branch named with the ID whose own commits were merged in. A commit that only cites the prototype ID, such as one reusing its code, is not flagged. It cannot see merges it has not fetched, a fast-forward or rebase merge with no such subject, a squash merge titled without spike, prototype code copied into another branch, or a clone elsewhere, such as an Orca worktree's repo. With no main clone there, it checks nothing.

## Into an item
Accepted opens an item at design. The prototype and its tryout notes are evidence for each design step, and the criteria come from the tryout notes. The item builds on its own branch, test first, and may reuse prototype code, never the prototype branch.

## Defaults the owner may change
Each lives in one place.
| Default | Today | Where |
|---------|-------|-------|
| Time box | 1 working day (Monday to Friday, not public holidays) | `PROTOTYPE_TIME_BOX_DAYS` in `tools/spiral.py` |
| Requests touching money, personal data or security settings start as an item | on | `PROTOTYPE_ENTRY` in `tools/spiral.py` |
| Bug fixes start as an item | on | `PROTOTYPE_ENTRY` in `tools/spiral.py` |
| Who can keep | the product owner only | `PROTOTYPE_KEEP_BY` in `tools/spiral.py` (`owner`, or `anyone` for any named person) |

Next, on keep: `process/1-item.md`.
