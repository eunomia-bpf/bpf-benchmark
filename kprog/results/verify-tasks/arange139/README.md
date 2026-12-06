Arm64 bounded-copy candidate collection handoff

Recorded 2026-12-06T14:44:44.087069+00:00.

The predecessor generation, comparison, submission and worktree drop all completed with exit 0. No new checker verdict is available at this handoff. No production change was landed.

Candidate commits (retained, unlanded):
- ef901cabe7 — Preserve native copy bounds in exact counted-loop lowering.
- 28dd46957a — Keep discarded-register forms outside counted copy matching.

Counts before -> after: Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6. Coordinator census reference remains arm64 263/349; no census refresh was run.

Three different B have first-load reservations owned by arange138: post-3JT6pR, post-7d0EC6 and post-fSeJSO. post-pzCbRM returned busy (3), with the same key as post-fSeJSO, and was not separately dispatched. Read-only lookups in arange139 still miss all four keys. No load was repeated, no claim was reacquired and no verdict was added.

Relay requests arange138-11.sh and arange138-12.sh remain queued. arange139-1.sh requests the spark1 driver PID/log without launching a load. No response or output archive has arrived, so there is no checker log to summarize with vlog.py. Generation PID 63542 and followthrough PID 68276 have ended. Upload service PID 97122 is live: python3 /workspaces/kprog-raw/arange138/load-server.py, port 19838. The actual Workspace pod address is 10.42.1.19. Keep that service until every submitted archive is collected. Spark driver PIDs are unknown until relay dispatch. No local generation, guest or task worktree remains.

Exact next step: consume relay responses arange138-11/12 and arange139-1; read each Spark driver log if an expected archive is absent, without repeating any load. Collect each uploaded phase once with arange138/collect.py if its *-collect.done is absent; verify its identity and index its verdict. Run coordinator/tools/vlog.py on each resulting checker log. A named gain permits restoring ef901cabe7 and 28dd46957a on current master in an arange continuation worktree, recording current freeze-open evidence and landing through wt.sh; then generate the still-refused cohort and aframe175 interval groups, compare retained B with bsame.py and claim each changed B before its single load. On refusal, map the first instruction to P and make the measured change. For the post-fSeJSO/post-pzCbRM shared key, collect the one claimed load and reuse its indexed result for the other context-identical request.

Blocker: relay requests have not been consumed; no Spark result is available. Expected completion cannot be determined until relay dispatch. Raw output and claims remain in /workspaces/kprog-raw/arange138/. The continuation should start when a relay response or result archive exists.
