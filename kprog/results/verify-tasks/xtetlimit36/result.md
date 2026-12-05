Production: no new change landed. Restored candidate 4b0b336aca (original 28fc145d62) and seven prerequisites, then saved and removed the task worktree.
Tetragon named cohort: 0/14 -> 0/14 accepted; retained 14/14 refused. Other applications outside scope. Zero generations and zero ordinary loads.
Indexed B at 28fc145d62 remains refused at B43028, processed 16777217. One permitted diagnostic capture is running separately.
Static evidence: B43027 maps to P0x25b7 (conditional jump after a 32-bit zero test); B43028 maps to x86_mem_access.h:82. Four explicit branches enter B43000–B43044. No live-state difference is claimed before the capture completes.
Background PIDs: driver 57256, vng 57260, qemu 57322. Expected finish: several minutes after 22:52Z, subject to guest completion.
Outputs: /workspaces/kprog-raw/xtetlimit36/diagnostic/{exit,end.utc,verdicts/,full-state.log.gz,histogram.json,diagnostic-summary.json,analyze.exit}. The runner analyzes and gzips automatically after the capture.
Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit36-20261205T225405Z. No task worktree remains.
Exact next step: inspect exit/analyze.exit; if successful, histogram B43028 and its four controlling branch edges and name differing register/stack values from histogram.json. Commit measured evidence, restore saved candidate stack in a fresh authorized worktree, make the semantics-preserving lowering supported by that measurement, generate/bsame/claim/load/add once, then land on a named gain. If capture ended without analysis, analyze the retained full-state.log once with diagnostic/analyze.py and gzip it after analysis. Do not start another capture.
Blocker: diagnostic capture has not completed; no measured cause yet. Session ends under the no-waiting rule.
