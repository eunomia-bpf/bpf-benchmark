# Next step

Start from kprog/results/verify-tasks/agenerr33/{verdicts.json,instruction-evidence.json,run.json} and /workspaces/kprog-raw/agenerr33/{histogram.json,source-map.json,diagnostic/full-state.log.gz}. The reconstructed source is /var/tmp/kprog-tmp/agenerr33/post-BYpc61.c, line 12041 (P 0xec8). Inspect the native continuation at 0xed0 (b.ne 0x2c20) and the origins of ARM64_X19 intervals reaching that comparison. Relevant compiler files are kprog/arm64/trusted_specializer.py, kprog/arm64/arm64_sim_direct.h, kprog/arm64/arm64_sim_local_bpf.h and kprog/verifier_range_shaping.h.

Create the next task worktree. Restore any needed candidate chain from /workspaces/kprog-raw/worktrees-saved/kprog-agenerr32-20261205T144313Z, whose tip is fe185caade57f30376e008bbe219b4efcc0a28cb. Use the measured comparison-state site to choose a semantics-preserving lowering reduction that preserves ARM64_X19 values, comparison flags, branch outcomes and static typing. No acceptance gain or sole-cause conclusion is established here.

Generate only the three still-refused named requests, compare each new B against the retained agenerr32 B with bsame.py, and retain the indexed verdict when unchanged. Claim and load each changed B once. Land if the named cohort gains. The old worktree has been dropped, so no TTL remains. No background jobs or infrastructure blocker remains.
