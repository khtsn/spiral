# Deploys

One row per deploy, newest last. `go` writes the first six cells when the release is approved: the items with the commits that were proved and reviewed, and one row for staging and one for production when staging comes right before production. A row with two or more items needs DevOps's safe at the merged commit in its own cell, with rollback, backup, order and timing; who, when. `can-deploy` writes Commit and Checked at once the merged commit holds exactly those items and passes the check command. The agent that deploys fills Values seen, what was read with the time, each item's values as read at this stage, and Result: ok, rolled back (with the time), or not deployed. A go covers its rows and rolling them back, nothing else (`process/1-item.md`, Ship).

| Deploy | Stage | Go by | Go at | Items (ID and commit) | Can't be undone, named in the go | Safe at the merged commit (two or more items) | Commit | Checked at | Values seen | Result |
|--------|-------|-------|-------|-----------------------|----------------------------------|-----------------------------------------------|--------|------------|-------------|--------|
