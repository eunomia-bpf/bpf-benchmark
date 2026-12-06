Completed the xpair9 step: derived count [1,110] supplies a proven loop-head index <=102; a semantics-preserving mask retains its bound through loop SSA.
Candidate 9d771826fa: Preserve proven x86 word-copy induction bounds across loop merges (215 production additions/16 deletions; 47 restored test lines; seven freeze rows).
Candidate fcb00090bd: Point word-copy interval evidence to its retained subset record (freeze evidence only).
Tracee named: 0/2 -> 0/2. Recorded x86 census: 299/385 unchanged; no census ran.
post-8wjan3: one generation, different from xpair7 by bsame, reserved claim, one load, refused after 16777217 processed at B50855, frame 400 B; index add succeeded.
First stop maps to P0x2190, a compiler stack reload; reason is processing limit 16777216, not a semantic refusal at that native read. Earlier P0x2194 refusal remains retained.
Subset checks: 715 induction identities, seven negative cases; restored cursor checks 192000 identities, 11 affine boundaries, six negative cases.
No gain: candidates saved, worktree removed: /workspaces/kprog-raw/worktrees-saved/kprog-xpair9-20261206T235404Z/.
Next: one permitted diagnostic state capture of this retained B with the established x86 runner; record instruction histogram, then change the measured source of state growth. Restore the saved candidates on current master for further production work.
Blocker: checker processing limit. No background jobs or pending claims. Raw /workspaces/kprog-raw/xpair9/; receipt kprog/results/verify-tasks/xpair9/.
