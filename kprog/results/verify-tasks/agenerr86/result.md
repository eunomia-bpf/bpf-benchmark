Candidate commit: c12507441306d5a984643b216c66c0be208af887 — Preserve a fixed bounded iterator for shared arm64 fills (unlanded).
Receipt: shared kprog/results/verify-tasks/agenerr86/; receipt commit to be added after commit.
Tracee named cohort 2/3 -> 2/3 retained; post-xKDiTz 0/1 -> 0/1 retained.
Static evidence: 5,201 native instructions; nineteen W22 recurrence sites; six incoming shared-fill edges including P+0x4ba8; W22 live across memset; W2 maximum 4095.
Checks: 16,384 helper comparisons passed; Python compilation and diff checks passed. No invariant tag substituted.
Generation running: supervisor PID 301214; pipeline PID 341618; server PID 302281; spark1 worker PID 1816061.
Expected finish approximately 02:40-03:00 UTC; output /workspaces/kprog-raw/agenerr86/pipeline.done, records.json, vlog-summary.txt.
Pipeline performs bsame, claim, at most one changed-B load, index add, and saves/drops the worktree after packaging. Candidate remains unlanded.
Next: read raw completion/records/drop logs; restore c125074413 and land only on gain, otherwise commit the new indexed verdict and first refusal instruction with the earlier verdict retained.
Blocker: no operational blocker. Generation remains in LLVM optimization; invariant stack-tag specialization still needs a static tag proof.
