Candidate saved; no production landing.
5c44e93251 — Retain scalar induction and count bounds in x86 word-copy loops (18 additions, 13 deletions).
Restored candidate commits: 8c35db3313, 2f0b934c2b, 0faf45a69e, 54d3d20876.
Focused checks: 375744 semantic comparisons; 715 induction identities; seven negative cases; 618 count identities over 4290 iterations passed.
post-8wjan3: generation 80.4 s; bsame different; claim reserved; one first load refused at B38010 after 15410 processed; stack 384 B. Index add succeeded.
First refusal: helper length R2 interval 0..4294967295 at native P0x21c0, not P0x2190. Native MOV ESI,EBP is P0x21bb.
Tracee named 0/2 -> 0/2. Recorded x86 census 299/385 unchanged; no census run.
Saved chain: /workspaces/kprog-raw/worktrees-saved/kprog-xpair13-20261207T005221Z. Worktree removed; compiler intermediates removed.
No background jobs or pending claims.
Next: Restore the saved five-commit chain on current master. Trace all predecessor edges into P0x21bb, EBP's native interval, and the MOV ESI,EBP length transfer to P0x21c0. Preserve the interval when proved; retain a genuine semantic refusal. Compare changed post-8wjan3 B against xpair13, claim and load once, then land on acceptance.
Blocker: helper-length interval at native P0x21c0.
