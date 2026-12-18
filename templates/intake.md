# Intake: <short title>

- Process version (from CHANGELOG.md):
- Linear:
Every request starts here, before it reaches a backlog. A new feature request that passed the prototype entry check comes here when the product owner keeps its prototype, with the From prototype line filled (`process/0-prototype.md`). The agent restates it, asks questions until it is clear, then routes and delegates it. A person confirms the route before work starts.

- Date received:
- From (who asked, where):
- Original request (copied word for word):
- From prototype (its ID, when the request started as one):

## 1. Restate and sharpen
Make the request deeper, not bigger (`rules/sharpen.md`).

- Research desk used for evidence and today's values (link to result, `rules/research.md`):
- Plain restatement (who needs what, and why):
- What a top professional in this field would do here that the request doesn't ask for:
- The rawest material they would start from, instead of what has already been summarised:
- The specific methods and tools they would use:
- What, other than the requester or the agent, would show the result is right (data, users, tests, a standard):
- Sharpened request (rewritten to ask for exactly that):
- Choices an experiment can settle (prototype them, then recommend from what was observed):
- Product or preference choices no experiment can settle (left to the owner, asked in section 2):
- [ ] Requester confirmed the sharpened request ("yes, that's it")

## 2. Socratic questions
Ask only the questions whose answer would change the route or the scope. Usually 2 to 4, one round at a time, aimed at the parts that score 2 in the ambiguity score below.

| Kind | Question to ask | Answer |
|------|-----------------|--------|
| Clarify the goal | What problem does this solve, and for whom? What does done look like? | |
| How well | How will we know it works well, not just that it works? What number makes users happy, and what number makes them stop? What is it today? | |
| Assumptions | What are we taking for granted? What if that is wrong? | |
| Evidence | What tells us this is needed (user feedback, data, a bug report)? | |
| Alternatives | Is there a simpler way to reach the same goal? What if we did nothing? | |
| Consequences | What could go wrong? Who or what else does it touch (money, data, security, many users)? | |
| Priority | What happens if this waits a week? What would you drop to make room for it? | |

## 2b. Ambiguity score (re-score after each round of questions)
Score each part: **0** = clear and confirmed, **1** = partly clear or assumed, **2** = unknown or disputed.

| Part | What "clear" means | Round 1 | Round 2 | Round 3 |
|------|--------------------|---------|---------|---------|
| Goal | The problem and who it is for are stated | | | |
| Done | Acceptance criteria someone could test, including measurable "how well" targets | | | |
| Scope | What is in and what is out | | | |
| Route | Which product or project, and owner | | | |
| Consequences | Known whether it touches money, data, security or many users | | | |
| Constraints | Deadline, budget, cost per agent run, tech limits | | | |
| Priority | Where it ranks against that backlog | | | |
| **Total (0-14)** | | | | |

Decision:
- **0 to 3: proceed.** Route and delegate.
- **4 to 6: proceed with care.** Full cycle only (no fast lane or simple lane). Write the open points as assumptions in the spec, and use the prototype step to test them.
- **7 to 14: not ready.** Ask another round of questions about the parts scored 2.

Hard stops, whatever the total:
- Goal, Done or Consequences scored 2: ask again before anything else.
- Fast lane needs a total of 2 or less, with Consequences at 0.
- Simple lane needs a total of 3 or less, with Consequences at 0.
- Ambiguity 4 to 6 on a big decision: consider a debate (templates/cycle/debate.md) before the owner decides.
- After 3 rounds still above 6: stop asking. Either the owner decides the open points, or open a research item (1 to 3 points) to find the answers.

- Final score:          Decision:          Rounds used:

## 3. Route
- Product or project (folder under products/):
  - If none fits: propose a new product folder, or mark as shared/
  - If it spans several products: split into one item per product, linked
- Item type: feature / bug fix / clarify requirement / small task / wording / research
- Complexity (1-21):         Effort (1-21):         Points (higher):
- Lane (fast lane, simple, full cycle or split):
  - Fast lane: 3 points or less, easy to undo, no money, data, security setting or many users
  - Simple: the default for features of 5 to 8 points, when a person ticks every line of 3a (`process/simple-lane.md`)
  - Full cycle: over 8 points, a 5 to 8 point bug fix, or 5 to 8 points with any line of 3a unticked (prototype step required)
  - Split: 21 points
- Top risk:
- Priority vs that product's backlog (above or below which item):

## 3a. Simple lane check (features of 5 to 8 points)
A person ticks every line, or the item goes to a full cycle. An agent never ticks these.
- [ ] Estimate is 5 to 8 points
- [ ] Easy to undo, behind a flag or a revert
- [ ] Touches no money, payments or billing
- [ ] Touches no personal or sensitive data
- [ ] Touches no security setting
- [ ] No large user reach (a person's judgment; no number is set)
- [ ] Stays inside one area of the product
- [ ] A new feature or a change to one, not a bug fix
- Ticked by (a person):

## 3b. UI check
- [ ] Does this request touch the UI? If no, skip.
- [ ] Design system exists and is approved for this product
- If missing: ask the owner "This product has no design system file. Should I generate one from the current code?" If yes, open a research item (3 points) using process/design-system-generation.md before the UI work starts.
- If it needs a new component, token or pattern: list it here for the owner to approve.

## 4. Delegate
| Part of the work | Who does it (agent role or person) | Agent (Codex / Claude) | Model | Effort | May do alone? | Needs sign-off from |
|------------------|------------------------------------|------------------------|-------|--------|---------------|---------------------|

Pick agent, model and effort with `process/3-delegate.md`. Simple lane items skip this table: the build uses the default for its class (`process/simple-lane.md`).

Default agent roles:
- **Research agent:** the research desk (rules/research.md), live web search only, agent and model from `process/3-delegate.md`. Alone.
- **Spec agent:** drafts spec and acceptance criteria. Alone, person approves.
- **Prototype agent:** builds the throwaway prototype. Alone.
- **Build agent:** writes code or content on a branch. Alone, merge needs a person.
- **Eval agent:** from the other vendor than the builder (`process/3-delegate.md`, eval row). Runs and judges the eval set and drafts the eval report. Alone, gate decision needs a person.
- **Person (owner):** anything that ships, spends money, reaches users or changes security.

## 5. Confirm and file
- [ ] Ambiguity score 6 or less (or owner decided the open points)
- [ ] Owner confirmed the route and delegation
- [ ] Added to products/<name>/backlog.md (or the fast-lane/ or simple/ file opened)
- [ ] portfolio.md updated if priority changed
- [ ] Questions and answers kept here for the record
