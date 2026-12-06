Production commits: none. Receipt commit: 8a5fe62bb3cf458171414e88cebbe5d908b37d17 Record branch joins and Boolean cache state growth (2114 receipt lines, zero production lines).
Tetragon named shared-B group: accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
Retained B at 3c17c36b19: refused; processed 16,777,217; first refusal B30518/P0x1f31; frame 504 B rounded 512 B.
Measured at B29998/B30037/B30468/B30494: cache-pair shapes 2 -> 6 -> 18 -> 54 as R8 advances 0/4/8/12; one packed-stack-tag shape throughout.
P0x1d5e and P0x1f31 each join two source routes: r12d=0 versus an indexed u32 load. Values differ by source semantics.
The incoming r12 tag differs at B30037 (0 in 168 records, 6 in five); after P0x1f23 it is scalar in all 173 B30468 and all 345 B30494 records.
Seven restored source paths match xtetlimit59. Zero production delta, generation, bsame comparisons, ordinary loads, new captures or index mutations.
Worktree saved and removed: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit64-20261206T041538Z.
No background jobs or PIDs remain.
Blocker: sampled Boolean alternatives carry different source values; a reduction needs an observable-result equivalence proof before lowering changes.
Exact next step: On the retained native CFG and source lifetimes, prove an accumulator reduction for res[4]: the only reads before overwrite are P0x2137/P0x213b/P0x213f/P0x2143, combined by AND at P0x214c/P0x214e/P0x2150 for ty==6 or OR at P0x2154/P0x2156/P0x2158 otherwise, then zero-tested at P0x215a. Account for loop exit length and initialization, and retain every observable effect. If the proof supports it, implement the reduction in lowering with native P unchanged, rather than replacing distinct Boolean values or changing checker limits. Keep the rounded frame <=512 B. Generate only the still-refused representative post-13aOPX with the worktree generator, compare with bsame.py, and claim/add one first load of a different unrecorded B. The existing capture needs no second capture or ordinary load.
