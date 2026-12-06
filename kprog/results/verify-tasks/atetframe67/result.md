Candidate 5d8324c98e — Retain pointer-cell selection intervals through spill lowering (unlanded, saved and dropped).
Tetragon post-JJoagQ: 0/1 -> 0/1; frame group retained count 0/16 -> 0/16. Other applications: zero generation and zero loads.
B at 5d8324c98e: indexed refusal B33804, P0x2fdc (filter_file_type, adds x2,x8,#8), 702715 processed, frame504 B. Verification source c65d03ba6587a59916d4e33853e8757c12664b10. bsame: different; one claim and one load completed by predecessor driver; this session zero generation/claims/loads.
Cause: ADDS flag lowering complements a map-value pointer. Exact BTF, native P and register trace are in kprog/results/verify-tasks/atetframe67/instruction-evidence.json.
Next: restore 5d8324c98e in a fresh wt.sh worktree, trace live flags and preserve P semantics and pointer typing in addition flag lowering; regenerate post-JJoagQ, compare and load changed B once, then land on gain before the other fourteen.
Saved /workspaces/kprog-raw/worktrees-saved/kprog-atetframe63-20261206T011849Z; worktree removed. Checked/stopped HTTP209292; generation208973 and driver209293 ended. No pending PIDs. Blocker: recorded B33804 type refusal.
Receipt: kprog/results/verify-tasks/atetframe67/ (commit recorded in file history).
