aframe181: completed predecessor promotion measurement and saved a materialization-scratch candidate.
Production candidate (saved, not landed): 726f8c89f6 — Reduce branch-local materialization scratch storage (4 additions, 5 deletions including freeze-open row).
Prior promotion: exit 134/signal 6; 6,186,748 KiB peak; 2:29.50; PromotePass on 4,749,996 entry instructions.
Candidate: 5,120 focused cases match; focused IR allocations 28 -> 24 across two materializations; instructions 390 -> 374.
Full preprocessor scalar declarations 721,933 -> 653,673, reducing 68,260 materialization scratch declarations.
Production post-5VMIVk frontend: signal 6; gen.py error; 77.6 s; timed generation peak 5,826,088 KiB; zero B.
Diagnostic g0 frontend: exit 0, 5,028,372 KiB, 57.50 s; local simplification exit 0 at 2,825,064 KiB in 48.35 s; 657,805 allocations and 4,652,813 entry instructions; promotion continues independently of removed worktree.
Counts before -> after (fixed aframe171 snapshot): bcc 23/23 -> 23/23; cilium 27/28 -> 27/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 137/169 -> 137/169; all 260/349 -> 260/349. Indexed coverage 260/326 unchanged.
Named requests: 20; zero B, comparisons, claims, loads, verdicts or landings.
Worktree saved and removed 11:20:37Z; saved path /workspaces/kprog-raw/worktrees-saved/kprog-aframe181-20261206T112037Z/.
Background: worker 118527; Python 118528. Expected completion about 11:25Z (estimate); see background.json for process snapshot and output paths.
Exact next step: Run /workspaces/kprog-raw/aframe181/summarize.py once measurement.rc exists; record candidate-instructions.json allocations and promotion exit/peak/last pass. If bounded, restore 726f8c89f6 in a new task worktree, implement a BTF-preserving bounded frontend, compare prescribed refused B with bsame.py, generate the named remaining requests and claim/load each changed B once. If still over the bound, reduce the largest named allocation expansion in candidate-instructions.json and measure it.
Blockers: production frontend address-space exhaustion; diagnostic promotion pending; BTF-preserving bounded frontend unresolved.
