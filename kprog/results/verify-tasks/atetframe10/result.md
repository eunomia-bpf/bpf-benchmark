# atetframe10 result

Completed the frame-cause alternative. Named Tetragon acceptance remains 0/16 before and 0/16 after. No checker loads, reservations or new verdicts.

Saved commits: 7043d15cb6 resolves paired payloads beside their tag reads; e6c3491281 materializes source-stack storage at each access. Neither landed. Cumulative production +88/-26, freeze rows +3, test lines 0.

baseline: post-BZEDvA 800 B, post-JJoagQ 800 B.
paired: post-BZEDvA 800 B, post-JJoagQ 800 B.
storage: post-BZEDvA 696 B, post-JJoagQ 696 B.

post-JJoagQ: slot 498 at -696 B; defining source operations [['0x297c', 'add sp, sp, #0x30']].
post-BZEDvA: slot 503 at -696 B; defining source operations [['0x29bc', 'add sp, sp, #0x30']].

Exact next step: resume the smallest applicable saved source state on current master and reduce source-stack address/index lifetimes across the zero stores and later paired accesses. Start from saved e6c3491281 on the current tag layout and shorten the SP-release interval scalars in kprog/arm64/arm64_sim_local_bpf.h ARM64_SIM_L_STACK_RELEASE_TO. Its deepest eight-byte value is spill436+135 / spill441+135, used across the source restoration pair; source_state_spill.reaching_stores records its three reaching stack-position adjustments. Then inspect ARM64_SIM_L_STACK_READ_OWNED_INTO and ARM64_SIM_L_STACK_WRITE_OWNED; this receipt's baseline/paired/storage frame, origins and values records; and the saved patches at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe10-20261205T071328Z. The paired ordering does not reduce the frame. Keep only frame-reducing changes. Compare newly generated B using bsame.py; a fitting changed representative receives its first load through vindex claim/load/add, followed by the other fourteen requests after representative gains.

Blocker: the representatives remain above the standard 512-byte frame limit. Generation and analysis finished. No running job, pending PID, expected finish time or claim remains. Worktree removed.
