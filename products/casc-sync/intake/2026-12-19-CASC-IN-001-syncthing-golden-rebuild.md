# Intake: CASC-IN-001 syncthing-golden-rebuild

- Process version (from CHANGELOG.md): 3.3.4
- Linear: ZAC-39 https://linear.app/zack-solutions/issue/ZAC-39/casc-in-001-syncthing-golden-rebuild id=18aaf9ce-500f-44ee-bbd1-4bee65393621
Every request starts here, before it reaches a backlog. The agent restates it, asks questions until it is clear, then routes and delegates it. A person confirms the route before work starts.

- Date received: 2026-12-19
- From (who asked, where): khtsn (owner), Claude session in spiral/
- Original request (copied word for word): "proof of concept: D:\StarCraft II\SC2Data, D:\Games\Jihun\SC2Data, D:\Games\Mitu\StarCraft II\SC2Data these folder are Star Craft II from blizzard and the main issue is when we trying to sync these game data to our machines, it got full download instead of patching or copy missing data since of CASC mechanism suggest way to sync it, currently we are using syncthing". Then: "so if we come with golden machine design, the other battle.net would patch it once then follow the golden machine instead?". Then: "log this one to linear as a sample mvp for syncthing".

## 1. Restate and sharpen
Make the request deeper, not bigger (`rules/sharpen.md`).

- Research desk used for evidence and today's values (link to result, `rules/research.md`): not used; evidence is read-only measurements on the three folders (all build 5.0.17.98745), kept in `products/casc-sync/evals/2026-12-19-poc/`. Golden (`D:\StarCraft II`) against Mitu: 188,452 of 188,864 blobs are in both with the same payload (99.72% of 24.61 GB), but only 9.4% of the bytes sit at the same archive and offset. Aligned fixed blocks, which is how Syncthing matches, reuse 9.1 to 9.3% at 128 KiB to 2 MiB (`fixed_block.txt`). Content-defined chunks (desync) reuse 77.4% at 64 KB average and 90.1% at 16 KB, leaving 5.56 GB and 2.43 GB (`cdc.txt`). Matching blobs by CASC key and rebuilding the golden archives from Mitu's blobs gave 25 of 25 archives byte-identical by SHA-256, with 70.8 MB fetched for 12 missing blobs and a 5.5 MB manifest (`rebuild.txt`). Each blob's 30-byte local header differs between installs, so the manifest carries the golden headers. Jihun lists 26 archives (24.56 GB) in its index but has only `data.000` and `data.001` on disk; those match the golden files in about 90% of aligned 1 MiB blocks, which suggests a copy of the golden layout that was later rewritten locally. On the golden machine `data.000` to `data.023` are unchanged since 2026-11-16 across the 2026-11-20 patch; only `data.024`, the `.idx` files and `shmem` changed. `shmem` holds the install path and the index version table, and no `.stignore` exists, so it is synced today.
- Plain restatement (who needs what, and why): the owner's team keeps StarCraft II on several machines and syncs the game folder with Syncthing. A machine whose archives were laid out by its own Battle.net install, or rewritten by Battle.net later, downloads nearly all 24.6 GB again although it already holds 99.7% of the content. They need each machine to fetch only what it lacks, and to stay in step with one golden machine after each patch.
- What a top professional in this field would do here that the request doesn't ask for: make the golden machine the only writer; build the new archives beside the old ones, verify every archive by hash, and swap only when all pass, so a failed run leaves the game playable; check free disk space first (about 25 GB during a rebuild); prove the result on the next real Blizzard patch, not only on today's state; find out what Battle.net does on a receiving machine before rolling out.
- The rawest material they would start from, instead of what has already been summarised: the `.idx` index files and `data.NNN` archives of the three installs; the Syncthing folder settings on both ends; the Battle.net Agent logs in `C:\ProgramData\Battle.net\Agent\Logs`.
- The specific methods and tools they would use: parse the CASC index (key to archive, offset, size); a manifest from the golden machine (per blob: key, position, size, 30-byte header; per archive: SHA-256); HTTP range requests for missing blobs; SHA-256 checks; Syncthing Receive Only folders with an ignore file; desync as the off-the-shelf baseline.
- What, other than the requester or the agent, would show the result is right (data, users, tests, a standard): SHA-256 of every rebuilt archive equals the golden machine's; after a rescan Syncthing shows the folder up to date with close to nothing transferred; the game starts and plays on the receiving machine; after the next Blizzard patch the receiving machine transfers about the size of the patch.
- Sharpened request (rewritten to ask for exactly that): a sample MVP with three parts. (1) The golden machine publishes a manifest of its archives. (2) A tool on a receiving machine rebuilds the golden archives from the blobs it already has, fetches only missing blobs, verifies each archive by SHA-256 and swaps them in. (3) A written Syncthing setup for receiving machines: Receive Only, `shmem` ignored, Battle.net kept from patching there. Shown on the Mitu folder: about 76 MB transferred against 24.6 GB today, and Syncthing reports it up to date.
- Choices an experiment can settle (prototype them, then recommend from what was observed): how the game and Battle.net react to a synced or a missing `shmem`; whether Battle.net on a receiving machine accepts a synced update as up to date (its own record is `C:\ProgramData\Battle.net\Agent\product.db`, outside the synced folder); whether Syncthing's Revert Local Changes fetches only the blocks Battle.net touched; whether Battle.net ever compacts archives on the golden machine; whether the rebuild can run in place with less than 25 GB spare.
- Product or preference choices no experiment can settle (left to the owner, asked in section 2): which program does the full download today; whether Battle.net or the game runs on the receiving machines; how many machines and over LAN or internet; own tool (about 76 MB) or off-the-shelf desync (2.4 to 5.6 GB and a chunk store on the golden machine); whether other Blizzard games are in scope; priority.
- [ ] Requester confirmed the sharpened request ("yes, that's it")

## 2. Socratic questions
Ask only the questions whose answer would change the route or the scope. Usually 2 to 4, one round at a time, aimed at the parts that score 2 in the ambiguity score below.

| Kind | Question to ask | Answer |
|------|-----------------|--------|
| Clarify the goal | Round 1: which program does the full download today: Syncthing sending the files again, or Battle.net downloading again after the sync? Does Battle.net or the game run on the receiving machines? | |
| How well | Not asked: today's value is measured (about 22.3 GB sent again of 24.61 GB); the target comes with the spec. | |
| Assumptions | Round 1: how many machines receive the game, and are they on one LAN or reached over the internet? | |
| Evidence | Not asked: the owner reported the full download and the measurements in section 1 reproduce it. | |
| Alternatives | Round 1: is a small tool of our own acceptable (about 76 MB for a machine like Mitu), or must it be off-the-shelf (desync: 2.4 to 5.6 GB, and a chunk store on the golden machine)? A one-time full copy of 24.6 GB per machine needs no tool at all. | |
| Consequences | Not asked: it writes game data on each receiving machine and touches no money or personal data. A bad rebuild costs one full download on that machine. | |
| Priority | Round 1: is this a sample to keep on file, or should it be built now, and ahead of what? | |

## 2b. Ambiguity score (re-score after each round of questions)
Score each part: **0** = clear and confirmed, **1** = partly clear or assumed, **2** = unknown or disputed.

| Part | What "clear" means | Round 1 | Round 2 | Round 3 |
|------|--------------------|---------|---------|---------|
| Goal | The problem and who it is for are stated | 0 | | |
| Done | Acceptance criteria someone could test, including measurable "how well" targets | 1 | | |
| Scope | What is in and what is out | 1 | | |
| Route | Which product or project, and owner | 1 | | |
| Consequences | Known whether it touches money, data, security or many users | 1 | | |
| Constraints | Deadline, budget, cost per agent run, tech limits | 2 | | |
| Priority | Where it ranks against that backlog | 2 | | |
| **Total (0-14)** | | 8 | | |

Decision:
- **0 to 3: proceed.** Route and delegate.
- **4 to 6: proceed with care.** Full cycle only (no fast lane). Write the open points as assumptions in the spec, and use the prototype step to test them.
- **7 to 14: not ready.** Ask another round of questions about the parts scored 2.

Hard stops, whatever the total:
- Goal, Done or Consequences scored 2: ask again before anything else.
- Fast lane needs a total of 2 or less, with Consequences at 0.
- Ambiguity 4 to 6 on a big decision: consider a debate (templates/cycle/debate.md) before the owner decides.
- After 3 rounds still above 6: stop asking. Either the owner decides the open points, or open a research item (1 to 3 points) to find the answers.

- Final score: 8 (before any answers)          Decision: not ready, round 1 questions are with khtsn          Rounds used: 1 asked, none answered

## 3. Route
- Product or project (folder under products/): casc-sync (new product, created 2026-12-19; owner khtsn taken from the other products, not yet confirmed). Everything in this section is proposed and waits on round 1.
  - If none fits: propose a new product folder, or mark as shared/
  - If it spans several products: split into one item per product, linked
- Item type: feature
- Complexity (1-21): 5        Effort (1-21): 5        Points (higher): 5
- Lane: full cycle (5 points, and it writes game data on other machines). The proof of concept in `products/casc-sync/evals/2026-12-19-poc/` already covers part of the prototype step.
  - Fast lane: 3 points or less, easy to undo, no money, data, security setting or many users
  - Full cycle: 5 to 13 points, or fails any fast lane check (prototype step required)
  - Split: 21 points
- Top risk: Battle.net or the game rejects a rebuilt or reverted store on a receiving machine and downloads everything again.
- Priority vs that product's backlog (above or below which item): first item in an empty backlog; rank against other products is asked in round 1.

## 3b. UI check
- [ ] Does this request touch the UI? If no, skip.
- [ ] Design system exists and is approved for this product
- If missing: ask the owner "This product has no design system file. Should I generate one from the current code?" If yes, open a research item (3 points) using process/design-system-generation.md before the UI work starts.
- If it needs a new component, token or pattern: list it here for the owner to approve.

## 4. Delegate
| Part of the work | Who does it (agent role or person) | Agent (Codex / Claude) | Model | Effort | May do alone? | Needs sign-off from |
|------------------|------------------------------------|------------------------|-------|--------|---------------|---------------------|
| Proof of concept (measure, rebuild check) | Research agent, done 2026-12-19 | Claude | Fable 5.2 | default | yes (read only) | none |
| Spec, build, eval | not delegated yet; waits on round 1 answers | | | | | khtsn |

Pick agent, model and effort with `process/3-delegate.md`.

Default agent roles:
- **Research agent:** the research desk (rules/research.md), live web search only, Opus 5.5 at extra high effort. Alone.
- **Spec agent:** drafts spec and acceptance criteria. Alone, person approves.
- **Prototype agent:** builds the throwaway prototype. Alone.
- **Build agent:** writes code or content on a branch. Alone, merge needs a person.
- **Eval agent:** runs the eval set and drafts the eval report. Alone, gate decision needs a person.
- **Person (owner):** anything that ships, spends money, reaches users or changes security.

## 5. Confirm and file
- [ ] Ambiguity score 6 or less (or owner decided the open points)
- [ ] Owner confirmed the route and delegation
- [ ] Added to products/<name>/backlog.md (or fast-lane/ file opened)
- [ ] portfolio.md updated if priority changed
- [ ] Questions and answers kept here for the record
