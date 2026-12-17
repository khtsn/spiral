# Git and reviews

## Branches and commits
- One branch per item, named <type>/<item-id>-<short-name> (for example feat/PAY-12-refund-limit).
- Small commits with a clear message: what changed and why. Agents note the model and effort in the commit body.
- Tests committed before or with the code they cover.

## Pull requests
- One item per pull request, small enough to review in under 30 minutes.
- Description: link to the item and spec, what changed, how it was tested, screenshots for UI.
- All four test levels relevant to the change pass in CI before review.

## Review checklist
- [ ] Does what the spec and acceptance tests say, nothing more
- [ ] Tests written first and not weakened
- [ ] Follows coding standards and the design system
- [ ] No secrets, personal data or new permissions without sign-off
- [ ] New agent-facing prose passed the no-prose rule
- [ ] Proof it works in the PR: commands run, their output, and the feature seen working
- [ ] Unslop lint passes on changed text, PR description and commit messages
- [ ] Comment review report attached; no comments outside the five exceptions
- [ ] Reviewer is not the builder; for agent-built code, a person approves the merge

## Merging
- Only a person merges. Squash or rebase per repo setting. Delete the branch after.
