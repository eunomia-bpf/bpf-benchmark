Arm64 Tetragon post-JJoagQ continuation

Candidate dbf40d1be9 generated successfully and bsame reported the same B as ceda645e53, digest e396b12b307129742de7033c71446a3755bf3029ba75490762630bddfcba1757. The indexed refusal is retained with zero new loads: instruction B118668, 4,564 processed instructions, frame 400 bytes. The predecessor worktree was saved and dropped. No load-results.json or vlog.txt was produced because comparison stopped before loading.

Named request counts before -> after: Tetragon 0/1 -> 0/1. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals belong to the coordinator census.

Next step: trace why the empty tied-register dependency correction produced unchanged B, continuing the saved dbf40d1be9 chain on current master.

Continuation: saved candidate 92268f8d6e restores the chain; 38 focused tests pass. Diagnostic compile PID 742559 and finalizer PID 745245 retain MIR and extract the map-offset-160 spill component before saving and dropping the worktree. Expected finish about 08:30 UTC. No new generation verdict or load is recorded. See result.md for the exact next step.
