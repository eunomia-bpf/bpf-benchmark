Candidate saved; no production landing.
2032f57fbf — Hoist invariant memory tag dispatch from x86 word-copy loops (47 additions, 2 deletions).
Restored candidates: 781f74eb4f, c4a3496344, 82fde93490.
Focused checks: 187872 state/memory/recovery/metadata comparisons across six loops, 715 induction identities, seven negative cases pass.
post-8wjan3: generated in 98.9 s; bsame different; claim reserved; one first load refused at B47589, processed 1901688, stack 384 B, sequence of 65537 jumps.
Native terminal is fused P0xf65-P0xf7b scalar-source/map-destination loop-exit test; P0x2190 was not reached.
Tracee named 0/2 -> 0/2. Recorded x86 census 299/385 unchanged; no census run.
Index add succeeded. No background jobs or pending claims.
Saved chain: /workspaces/kprog-raw/worktrees-saved/kprog-xpair12-20261207T003843Z/. Worktree removed.
Next: Restore saved candidate chain on current master. Replace or restructure the fused ordinary loop at P0xf65-P0xf7b so it preserves the proven count bound through its backedge and avoids jump-sequence expansion. Preserve each recovered read, ordered store, final registers and flags; check its focused inputs before generating post-8wjan3, compare latest retained B and load only changed B once.
Blocker: jump-sequence complexity in the first specialized word-copy loop.
