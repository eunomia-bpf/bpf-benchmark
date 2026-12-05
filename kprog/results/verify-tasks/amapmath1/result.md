Status: all 15 named requests have current landed-source verdicts and per-request source/B/checker evidence. No production patch. Tetragon named cohort remains 0 accepted / 15 refused; 0 generation errors. 15 generations, 2 first loads, 13 indexed reuses.

Source and verify commit: fa5d6077f7c8a8ee18d2d5df72b801273a660fb8.

Next step: trace the interval reaching the size-error path and probe-helper source argument. Start with /workspaces/kprog-raw/amapmath1/evidence.json and programs.tsv, then the linked proof object named by the post-5sOQk2 row (trusted_arm64.proof.o beside its B). Native offsets 0x4ec-0x50c, 0x838-0x858, 0x978-0x9a4 and 0x9f8-0xb30 contain the size update, spill, selection and helper call. The variant post-Z9ztjU uses CSEL 0x6d4 and ADDS 0x7c8. Source lowering is in kprog/verifier_shaping.py and kprog/arm64/arm64_sim_local_bpf.h and kprog/arm64/arm64_sim_direct.h. Preserve the established W-register zero extension; a sign extension changes P semantics.

Blocker to an acceptance patch: no discrepancy has been established between P and B at the refused arithmetic. The task's presumed sign extension is absent in P. Earlier interval preservation and probe-helper argument representation remain unresolved; no unproved rewrite was applied.

All generation and loads completed. Worktree dropped. No generation/load PID remains. Both Spark workers finished and the task HTTP transport was stopped. Its retired PID is recorded in /workspaces/kprog-raw/amapmath1/server.pid.
