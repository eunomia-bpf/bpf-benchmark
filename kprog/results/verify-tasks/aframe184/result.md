aframe184: reduced tag-update frontend temporary storage; candidate saved, not landed.
Production candidate cb46104d9c — Reduce tag-update frontend temporary storage (33 additions, 24 deletions across header sources and freeze-open rows).
Predecessor promotion: exit 134/signal 6; peak 6,186,540 KiB; 2:39.50; PromotePass on 4,652,813 entry instructions.
Focused tag updates: 99,840 cases match at O0 and O2; allocations 35 -> 18; instructions 387 -> 358.
Materialization: 5,120 cases match parent; allocations 28 -> 24.
Reduced module: allocations 657,805 -> 580,642; entry instructions 4,652,813 -> 4,543,877; tmp allocations 104,780 -> 73,007.
Production post-5VMIVk frontend: signal 6; gen status error; 74.8 s; timed worker peak 5,850,152 KiB; zero B.
Diagnostic g0 frontend: exit 0; 5,061,760 KiB; 54.58 s. Local simplification: exit 0; 2,835,152 KiB; 43.70 s.
Counts before -> after (aframe171 snapshot): bcc 23/23 -> 23/23; cilium 27/28 -> 27/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 137/169 -> 137/169; all 260/349 -> 260/349. Indexed coverage 260/326 unchanged.
Named requests: 20 (Tracee 13, OTel 7); zero B, comparisons, claims, loads, verdicts or landings.
Worktree saved and removed at 11:36:37Z: /workspaces/kprog-raw/worktrees-saved/kprog-aframe184-20261206T113637Z/.
Background promotion: worker 137071, Python 137073, opt 138362; last observed PromotePass on 4,543,877 entry instructions; expected finish about 11:42Z (estimate).
Outputs: /workspaces/kprog-raw/aframe184/{measurement.rc,promotion.time,promotion.log,candidate-instructions.json,background.json}.
Exact next step: once measurement.rc exists, run /workspaces/kprog-raw/aframe184/summarize.py and record promotion exit/peak/last pass. If bounded, restore cb46104d9c in a new task worktree, implement a BTF-preserving bounded frontend, compare the prescribed refused B with bsame.py, and generate/claim/load each changed eligible named B once. If still above the bound, trace the remaining 73,007 tmp and 62,250 __a64_l_reg allocations and reduce the largest source expansion.
Blockers: production frontend address-space exhaustion; diagnostic promotion running; BTF-preserving bounded frontend unresolved.
