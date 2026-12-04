# atetframe3 result

Completed the frame-cause alternative with two saved production candidates and four offline object generations. Tetragon named cohort accepted 0/16 before and 0/16 after; sixteen earlier refused observations remain retained. Zero loads and zero claims. No candidate landed.

Saved commits: b5cb7348cb End released arm64 stack pointer carrier lifetimes; efcecae97e Release private pointer carriers within arm64 helper expansion.
Saved worktree commits and patches: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe3-20261204T185430Z
Frames post-JJoagQ / post-BZEDvA: 4046a32205 664/664; b5cb7348cb 672/680; efcecae97e 672/680 bytes. The two revisions produce identical B per representative.

Exact next step: begin from the earlier 664-byte cumulative candidate 4046a32205 saved at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe2-20261204T182932Z. Reduce simultaneous scalar release predicates at helper PCs 0x1444 (post-JJoagQ) and 0x1494 (post-BZEDvA), where the current source-SP analysis merges multiple native call paths. Start with kprog/arm64/micro-prog/generate_micro_sim_proofs.py (helper_sp_states), kprog/arm64/micro-prog/arm64_abi.py (collect_layout), kprog/arm64/arm64_sim_local_bpf.h (STACK_RELEASE), kprog/verifier_shaping.py (frame_allocation), this receipt's release-conditions.json and frame-evidence.json, and raw reaching-flag-origins*.json / release-sp-value.json. Preserve each architectural byte and full pointer. Generate the two representatives, compare with retained B, and load a changed B only after its frame fits 512 bytes, using the shared claim protocol. Continue the other fourteen after representative gains.

Blocker: remaining frames exceed 512 bytes; no named acceptance gain. Background generation/load/analysis jobs: none. No pending PID or expected finish time.
