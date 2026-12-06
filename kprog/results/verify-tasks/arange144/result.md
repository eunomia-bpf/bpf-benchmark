Collected the single retained-B diagnostic; implemented joint residual-copy selection.

Candidate production commits (unlanded):
- b0b1cb5a9a — Preserve exact counted-copy exit registers and comparison (restores a0206a8943).
- 59bb8db8e4 — Read counted-copy lengths at their native operand width (restores b6dec99792).
- c8c2436ff6 — Select native residual-copy transfers from one invariant length.
- c4f3234352 — Require native fallthrough adjacency in residual-copy selection.

The arange143-3 relay completed with exit 0 and the diagnostic archive arrived at 18:38Z. The one recorded diagnostic remains beside the retained refusal at b6dec99792; no ordinary load was repeated. The capture filled its 1,073,741,823-byte buffer and contains a prefix of 777,191 instruction visits at 707 distinct instructions. Source lines match for 697 of these 707 instructions. Matched source-label groups P0x1680 (247150 visits), P0x16d4 (134657), and P0x16c4 (77565) together contain 59.11% of prefix visits. These are byte, halfword and word residual-copy paths. The joint change selects the existing 4/2/1 transfers once from the unchanged residual bits; it retains access order, register writes, W wraparound, flags and the original exit. It requires one entry and exact fallthrough adjacency.

Focused checks: 860160 ordered-operation/index comparisons across four request contexts, all 4096 bounded lengths, seven indices including 32-bit wraparound, and all matched residual-copy sites. Added external incoming edges are excluded. The load macro initializes the recovered value to zero before its existing read-fault branch (arm64_sim_local_bpf.h:2066), so the candidate retains the existing recovered-load behavior.

The attempted general loop-plan composition selected identical plans for all four requests and was saved as composition-attempt.patch without committing it. Native P0x95c has two incoming entry edges, P0x930 and P0xbe0, in the measured P0x944 region. The existing single-entry planner excludes it. No new diagnostic was run for that representative.

Counts before -> retained after: Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6; census reference arm64 263/349 -> 263/349. All four retained-B context lookups remain refused. No new candidate verdict or production landing is claimed.

Background work: generation shell PID 243925; pipeline PID 243926. Source is c4f3234352 in /var/tmp/kprog-worktrees/kprog-arange144. Generation uses task CPUs 8-19, three workers and a 6 GiB per-generation limit. The initial c8c2436ff6 generation was stopped before any load to add the adjacency premise; generation-attempt1.json and its log are retained. Current output is /workspaces/kprog-raw/arange144/gen; generation.log and generation-exit.txt record completion. Expected generation and first-load collection: around 19:10Z, an estimate.

The pipeline compares each B with the retained B using bsame.py, constructs its own map context, and claims only changed B. Retained (exit 0) and busy (exit 3) claims stop before loading. Reserved (exit 1) requests are packaged with the source-pinned verification driver and dispatched by relay arange144-11/12 to Spark1/2 with 16 GiB guests. The upload server uses port 19844 at the observed pod address 10.42.1.20; its PID will be written to load-server.pid. Each upload is identity-checked and indexed by collect.py. Submission records are jobs.json, load-records.json and submission.log; results are results/<phase>/ and <phase>-verdicts.json. The pipeline saves and drops the task worktree on exit, retaining its commits under /workspaces/kprog-raw/worktrees-saved/.

Exact next step: read generation-exit.txt, comparison-exit.txt, candidate-comparison.json, submission-exit.txt and each <phase>-collect.done; inspect the relay responses and worker logs if a result is missing, without repeating a claim or load. Summarize new checker logs with coordinator/tools/vlog.py. If a named request gains acceptance, restore the four candidate commits in a fresh wt.sh worktree if the pipeline has dropped this one, land with wt.sh land, and commit the completed receipt using csub/commit.sh. If all changed B are refused, record each verdict and its first instruction, retain the measured histogram, and continue from that evidence. Stop only the upload-server PID this task started after collections finish. Do not regenerate or reload an unchanged or retained accepted B.

Blocker to landing: the candidate has no collected first-load verdict yet. Background jobs are the only remaining dependency in this session.
