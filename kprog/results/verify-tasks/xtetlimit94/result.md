xtetlimit94: measured-cause step complete; no production landing.
Candidate 7b0fec6c07 Reapply measured native cursor and saved-cell lowering (nine files, +1719/-52; saved).
Receipt 801c5b5cc2 Record native cursor diagnostic and continuation state (six receipt files, +120 lines); completion receipt follows.
Tetragon 0/14 -> 0/14; named representatives 0/2 -> 0/2. Other applications unchanged, not run.
No generation, bsame comparison, ordinary reload or index change. Existing e58890358f B refusals remain.
One diagnostic completed: processed 16,777,217; frame 504 B; total states 831,590; peak 4,538.
Captured 822,143 visits / 4,499 instructions; B37572..B39818 has 538,893 visits; B37579 has 2,292.
B37576/R1: one numeric base signature [12,1035]. B37577 adds cumulative advance, producing 75 numeric cursor signatures; these persist at B37578/R9 and B37579/R9, with upper bounds 1035..1395. Fresh IDs counted separately.
All 2,691 generated-source records matched; empty BTF source strings remain unassociated.
Saved candidate: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit94-20261206T105353Z; worktree removed 10:53:53Z.
All jobs finished; capture and analysis completed 10:54:06Z. Outputs: /workspaces/kprog-raw/xtetlimit94/diagnostic/{histogram.json,summary.json,visits.json,full-state.log.gz}; measured-cause.json is in its parent.
Exact next step: restore 7b0fec6c07 in a fresh wt.sh worktree; derive a semantics-preserving cursor representation from the 75 measured signatures, retaining comparisons, modulo-2^32 arithmetic, tags and frame lifetime, frame <=512 B. Generate the two named representatives, bsame against xtetlimit92, claim and first-load only changed reserved B, and land on a named gain before covering the other twelve.
Blocker to landing: no named acceptance gain. Measurement stopping criterion is complete.
