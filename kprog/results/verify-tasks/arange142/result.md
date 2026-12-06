Generation recovery and first-load submission completed; first verdicts are pending.

Candidate production commits, unlanded:
- a0206a8943 — Preserve exact counted-copy exit registers and comparison.
- b6dec99792 — Read counted-copy lengths at their native operand width.

arange141 generated all four named requests successfully. Its comparison process exited 139 before any claim or load, and its worktree was saved and removed. arange142 reran only that read-only comparison successfully; no generation was repeated. Each B differs from its retained predecessor and had no indexed verdict. Rounded call-chain frames: post-3JT6pR and post-7d0EC6 512 B; post-fSeJSO and post-pzCbRM 448 B.

Three distinct keys were reserved by this call (claim exit 1): post-3JT6pR, post-7d0EC6, post-fSeJSO. post-pzCbRM returned busy (exit 3): its canonical B and actual load-context key equal post-fSeJSO's reservation. It was neither claimed again nor loaded. Retain that single eventual verdict by lookup.

Submission: relay requests arange142-1.sh (Spark1: post-3JT6pR then post-fSeJSO) and arange142-2.sh (Spark2: post-7d0EC6). Guest loads use 16 GiB outside generation limits. Source identity is b6dec99792; verify_guest.py is read directly from that commit and included in each hashed archive. The unmodified verify-b binary and existing image are retained. HTTP uses actual Workspace address 10.42.1.20:19842 (hostname -I); no worktree was required for this recovery.

Background HTTP PID 66727; worker PIDs will be in spark-relay/res/arange142-1.out and arange142-2.out, and /home/yunwei37/kprog-verify/arange142-load/worker.pid on each host. Output root /workspaces/kprog-raw/arange142/. Expected completion by about 2026-12-06 16:31Z after relay dispatch; relay availability and guest completion determine the actual time. jobs.json, load-records.json and per-phase identity files name every input. Upload invokes collect.py once, records verdicts through vindex add and writes arange142-00N-collect.done. No load has been repeated.

Counts before -> retained after: Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6. Census reference arm64 263/349 remains unchanged. No new verdict or production landing is claimed in this receipt.

Exact next step: inspect relay results and arange142-001/002/003-collect.done, each collect.log, and each -verdicts.json. Summarize every new checker log once with coordinator/tools/vlog.py, recording the verdict, processed count and first refusal instruction. Reuse post-fSeJSO's indexed key for post-pzCbRM without claim/load. On named acceptance restore a0206a8943 plus b6dec99792 into a fresh wt.sh task worktree on current master, check current freeze-open rows and focused tests, then land the candidate. Cover only still-refused cohort and aframe175 interval requests after the landing. Otherwise map the first refusal to P and obtain the permitted processing-limit diagnostic once for that B before another lowering change. When collection finishes, stop this task's HTTP PID 66727. No task worktree remains.

Blocker: first Spark verdicts are pending. No session waits for the jobs.
