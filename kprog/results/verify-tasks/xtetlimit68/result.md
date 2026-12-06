Production candidate: 299a72e667 Fold the closed second Boolean result lifetime during specialization (1241 added/39 removed production lines; 320 record lines). Not landed.
Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14. One generation; different B; one indexed load; refusal at B36680, 16,777,217 processed, frame 504 B rounded 512 B. Verification source ce03d1dc984652c0cade5beeb7ecbb5248bb3998.
Completed the retained capture's state/source analysis and implemented the guarded second reduction. Checks: 13 earlier negative premises, 15 second-lifetime negative premises, 70 algebra cases, 2731 unchanged rendered blocks and 16 intended changed blocks.
New refusal B36680 is in x86_sim_bpf_zero_flag, mapped to P0x2264 cmp esi,edx. Source bytes, mappings, index claim/add, generated identity and checker log are retained in the receipt.
No job remains. The candidate stack is saved and the task worktree dropped; no production change landed.
Exact next step: restore the saved candidate in the next task worktree; inspect B36680/P0x2264 using the retained log/source map, capture this new B once if state differences are needed, and select source-equivalent zero-flag lowering. Do not regenerate or reload the indexed B to confirm it.
Blocker to landing: named group remains refused at the processing limit.
Saved stack: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit68-20261206T052449Z. Record candidate 04b6ab9adb (268 added/1 removed record lines).
