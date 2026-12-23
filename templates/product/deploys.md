# Deploys

One row per deploy, one item each, newest last. `go` writes the first six cells when the owner approves the release: the item with the commit that was proved and reviewed, in one row, or a staging and a production row where the product has staging. They deploy one after another, in merge order. `can-deploy` writes Commit and Checked at once the merged commit holds exactly that item and passes the check command. The agent that deploys fills Values seen, what was read with the time, the item's values as read at this stage, and Result: ok, rolled back (with the time), or not deployed. A row covers its deploy and rolling it back, nothing else (`process/1-item.md`, Ship).

| Deploy | Stage | Go by | Go at | Item (ID and commit) | Can't be undone, named in the go | Commit | Checked at | Values seen | Result |
|--------|-------|-------|-------|----------------------|----------------------------------|--------|------------|-------------|--------|
