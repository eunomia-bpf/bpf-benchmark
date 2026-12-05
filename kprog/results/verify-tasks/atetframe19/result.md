# Next step

Choose a semantics-preserving lowering that changes the measured derived-index live ranges; access-local index materialization at 77d8d75049 emits bytecode identical to d2afbddbfa and does not reduce the frame. Start with frame-cause.json and function-frames.json here, /workspaces/kprog-raw/atetframe19/slots.py and deep-definitions.py, and /workspaces/kprog-raw/atetframe18/root-slices.py. The source entry is kprog/arm64/arm64_sim_local_bpf.h: ARM64_SIM_L_STACK_ACCESS_INDEX, ARM64_SIM_L_STACK_STORAGE_AT, the stack read/write macros and release macros. Preserve the root -192 source index and all byte/tag operations.

The atetframe18 worktree is removed. Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe18-20261205T105155Z. Candidate commits: 67a0578f90628b40728f697d006a0d38a4803448 and 77d8d75049a897b8d5b9ca018e6d5431970dffa6. Begin the next implementation in a fresh task worktree through wt.sh. The 696-byte baseline and 712-byte release candidate retain their own measurements; no candidate acceptance was recorded.

Blocker: both measured main frames are 712 bytes, rounded to 736, above the 512-byte limit. Both candidates are identical to the release candidate. After a new lowering, generate the two representatives from that worktree, compare with bsame.py, and claim/load each genuinely changed B once if its call chain fits. Land only after named requests gain, then continue the other fourteen.

There are no running jobs or reserved verdict keys from this session. The slot-analysis shell PID 752313 finished with analyze.rc 0. Tetragon retained acceptance remains 0/16.
