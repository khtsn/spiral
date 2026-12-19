# casc-sync: handoff (2026-12-19)

Status of the sample MVP for syncing Blizzard game data (CASC) with Syncthing, written so a later session can pick it up without the chat history.

## Where it stands
- Stage: intake, not routed. `CASC-IN-001` scores 8 on ambiguity; round 1 questions are with khtsn and none are answered.
- Linear issue: ZAC-39 in project MVPs (team ZAC), state Backlog. The findings and the open questions are in a comment on the issue.
- Nothing is built. The proof of concept only read the game folders. No Syncthing setting was changed.
- Nothing is committed to git. `products/` was already untracked before this work.

## Files
- Intake (the record, with all numbers): `products/casc-sync/intake/2026-12-19-CASC-IN-001-syncthing-golden-rebuild.md`
- Product overview: `products/casc-sync/overview.md`
- Scripts and raw results: `products/casc-sync/evals/2026-12-19-poc/`

## What was found
- The three folders are the same build (5.0.17.98745): golden `D:\StarCraft II`, `D:\Games\Mitu\StarCraft II`, `D:\Games\Jihun`.
- Golden and Mitu hold 99.72% of the same content by CASC key, but only 9.4% of the bytes sit at the same archive and offset. Syncthing matches aligned blocks, so it can reuse about 9% and sends about 22.3 GB of 24.61 GB again.
- Rebuilding the golden archives from Mitu's own blobs gave 25 of 25 archives byte-identical by SHA-256. It needs 70.8 MB of missing blobs and a 5.5 MB manifest.
- desync (content-defined chunks) would leave 5.56 GB at 64 KB average chunks and 2.43 GB at 16 KB.
- Each blob's 30-byte local header differs between installs, so a rebuild takes the header from the golden machine and the payload from the local copy.
- Jihun lists 26 archives in its index but has only `data.000` and `data.001` on disk. It needs about 22.6 GB whatever the method.
- `shmem` holds the install path and the index version table. No `.stignore` exists, so it is synced today.

## Design agreed in the chat
- One golden machine is the only one Battle.net patches.
- Every other machine is converted once to a byte-copy of the golden `SC2Data` (full copy, or the rebuild tool), then follows the golden machine through Syncthing as a Receive Only folder with `shmem` ignored.
- Battle.net must not patch a receiving machine, not even once: each write puts data at its own positions and the copy stops matching.

## Not tested
- How the game and Battle.net react to a synced or a missing `shmem`.
- Whether Battle.net on a receiving machine accepts a synced update as up to date. Its own record is `C:\ProgramData\Battle.net\Agent\product.db`, outside the synced folder.
- Whether Syncthing's Revert Local Changes fetches only the blocks Battle.net touched.
- Whether Battle.net ever compacts archives on the golden machine.
- Whether the game starts from `StarCraft II.exe` without the Battle.net app.
- The Battle.net Agent likely writes to the store without a patch: it started at 18:02:23 on 2026-12-19 and `data.024` changed at 18:02:24. That is a timestamp match, not a confirmed cause.

## Waiting on khtsn (round 1)
1. Which program does the full download today, Syncthing or Battle.net? Does Battle.net or the game run on the receiving machines?
2. How many machines receive the game, and are they on one LAN or over the internet?
3. Own small tool (about 76 MB for a machine like Mitu), or off-the-shelf desync (2.4 to 5.6 GB and a chunk store on the golden machine)?
4. Keep as a sample on file, or build now, and ahead of what?
5. Confirm the choices made for the product: owner khtsn, Linear project MVPs, proposed route (feature, 5 points, full cycle).

## Next steps
1. Write the answers into section 2 of the intake and re-score section 2b.
2. At 6 or less, get the route confirmed, then run `python3 -I tools/spiral.py new-cycle casc-sync syncthing-golden-rebuild`.
3. In the prototype step, test the points under "Not tested" on one receiving machine before any rollout.
4. After each change run `check`, `board`, and `linear sync casc-sync --only=CASC-IN-001 --apply`.

## Running the scripts again
All of them only read. Run from the spiral folder with `python3 -I`, the golden folder first.
- `products/casc-sync/evals/2026-12-19-poc/casc_compare.py` `<golden SC2Data> <other SC2Data> [more]`: shared blobs by key, same-position share, blob sizes. Seconds.
- `products/casc-sync/evals/2026-12-19-poc/fixed_block_overlap.py` `<golden SC2Data> <other SC2Data>`: what aligned blocks can reuse. Reads about 50 GB.
- `products/casc-sync/evals/2026-12-19-poc/casc_rebuild_check.py` `<golden SC2Data> <other SC2Data> [archive numbers]`: rebuilds each golden archive in memory and compares SHA-256. Reads about 50 GB, roughly 20 minutes.
- `products/casc-sync/evals/2026-12-19-poc/cdc_overlap.py` `<desync.exe> <work dir> <golden SC2Data> <other SC2Data> [min:avg:max KB]`: needs desync, built with `go install github.com/folbricht/desync/cmd/desync@latest`. Writes index files to the work dir (about 150 MB), so point it at scratch.

## Cautions
- The golden folder is live: Syncthing folder `sc2`, send only, shared with 2 devices. Keep to reading it.
- The numbers are from 2026-12-19. A Blizzard patch or a Battle.net run changes them; run `products/casc-sync/evals/2026-12-19-poc/casc_compare.py` again before quoting.
- Drive C: was 96% full on 2026-12-19. The chat scratch folder used for the proof of concept was deleted that day; desync has to be built again to run the chunk comparison.
