# atetframe8 result

Completed the frame-cause alternative. Tetragon named cohort accepted 0/16 before and 0/16 after; all sixteen earlier refusal records retained. Zero checker loads or claims.

Saved candidate 8ef3a1ebda: paired-load tag packing plus saved prerequisites, +68/-13 production lines and three freeze rows. Both representative B differ from 63fa188a2d; both frames grew from 640 to 848 B. The candidate has no checker verdict and did not land.

Deepest eight-byte slots at -848: JJoagQ 510 / post-frame 78 holds the source-stack byte index for the second zero store at native PC 0x5e4; BZEDvA 515 / post-frame 78 holds its provenance word index at native PC 0x634. These values reach the later strh w9,[sp,#48] at 0x6a4 / 0x6f4. frame-origins.json and deepest-values.json record machine reaching definitions, source lines and B indices.

Exact next step: start from a77a4b697d with its saved range/helper prerequisites (the 640 B state), and try constant-preserving paired-tag storage in ARM64_SIM_L_PAIR_MEM_STEP, kprog/arm64/arm64_sim_local_bpf.h. Keep statically known scalar tag pairs visible instead of applying unconditional opaque packing. Generate both representatives with the worktree gen.py; compare with retained B through bsame.py; load a representative once only if its frame fits 512 B through claim/load/add. Continue the other fourteen after representative gains. Start from this receipt, /workspaces/kprog-raw/atetframe8/{frame-comparison2.json,frame-origins.json,deepest-values.json}, and the predecessor masked-origins.json.

Blocker: both frames exceed 512 B by 336 B. Saved candidate: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe8-20261205T061555Z. Worktree removed; no running generation, analysis or guest jobs, no pending PID or expected finish time.
