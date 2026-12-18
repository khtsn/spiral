# Git and reviews

## Branches and commits
- One branch per item, named <type>/<item-id>-<short-name> (for example feat/PAY-12-refund-limit).
- A prototype's preview branch is spike/<prototype ID>-<short-name> (for example spike/PAY-P-003-refund-preview). It is a draft: never merged to the default branch, never released. A lane that reuses its code does so on the lane item's own branch, with tests (`process/0-prototype.md`).
- Small commits with a clear message: what changed and why. Agents note the model and effort in the commit body.
- Tests committed before or with the code they cover.

## Pull requests
- One item per pull request, small enough to review in under 30 minutes.
- Description: link to the item and spec, what changed, how it was tested, screenshots for UI.
- All four test levels relevant to the change pass in CI before review.

## Keep PRs scoped
- If a bug fix grows into a churning hardening effort in an adjacent area, split it: ship the small real fix now, and open the hardening as its own follow-up designed cleanly from the start.
- Don't let one PR collect rounds of edge-case patches.
- Judge a PR by its diff size and net-new surface: fewer lines and zero migration wins. Clearing review findings efficiently is not the same as the PR being good.

## Review checklist
- [ ] Does what the spec and acceptance tests say, nothing more
- [ ] Small diff, no net-new machinery or migration without a stated reason; fixes the root cause, no symptom guards
- [ ] Tests written first and not weakened
- [ ] Follows coding standards and the design system
- [ ] No secrets, personal data or new permissions without sign-off
- [ ] New agent-facing prose passed the no-prose rule
- [ ] Proof it works in the PR: commands run, their output, and the feature seen working
- [ ] Unslop lint passes on changed text, PR description and commit messages
- [ ] Comment review report attached (simple lane items have none: `process/simple-lane.md`); no comments outside the five exceptions
- [ ] Reviewer is not the builder; for agent-built code, a person approves the merge

## Merging
- Only a person merges. Squash or rebase per repo setting. Delete the branch after.
