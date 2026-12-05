# atetframe7 result

Completed the frame-cause alternative. Tetragon named cohort accepted 0/16 before and 0/16 after. Zero checker loads and claims; all earlier verdicts retained.

Saved candidates: 6144f06052 and a77a4b697d prerequisites; 79239da70d byte-addressed register-tag experiment (+52/-3 production and one freeze-opening record). No production candidate landed.

Both frames: 640 B at retained 63fa188a2d -> 1024 B at 79239da70d; both changed B. Full-byte layout checks passed in both representations. Deepest candidate slots: JJoagQ 598 and BZEDvA 603, eight bytes at -1024, four references each, holding derived addresses r1-4088 for source ldr w9, [x19, #8]. Exact source and B locations are in frame-origins.json. masked-origins.json traces the predecessor's masked tags to the packed source-stack tag array and the paired x8/x9 loads and stores.

Exact next step: restore the saved prerequisites to a77a4b697d; keep its register-local tags. Reduce __a64_pm_t0/__a64_pm_t1 merge storage in ARM64_SIM_L_PAIR_MEM_STEP, kprog/arm64/arm64_sim_local_bpf.h, following masked-origins.json and the predecessor frame-origins.json. Generate and measure both representatives; bsame.py precedes any first load of a changed fitting B through claim/load/add. Continue the other fourteen after representative gains.

Blocker: both current frames exceed 512 B by 512 B. Raw output: /workspaces/kprog-raw/atetframe7/. No background job or pending PID.

Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe7-20261205T055458Z; removed after saving the three candidate commits.
