# Deploys

One row per deploy, newest last. `go` writes the first six cells when the owner says go; the agent that deploys fills Commit, Values seen and Result (ok, or rolled back). A go covers this row's deploy and rolling it back, nothing else (`process/1-item.md`, Ship).

| Deploy | Stage | Go by | Go at | Items | Can't be undone, named in the go | Commit | Values seen | Result |
|--------|-------|-------|-------|-------|----------------------------------|--------|-------------|--------|
