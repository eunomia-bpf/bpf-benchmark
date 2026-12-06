Commits:
dd703250fe Exclude non-stack address operands from numeric frame-cell dispatch (saved candidate; 10 production lines added, 1 replaced, plus freeze evidence).
Nine restored prerequisites are listed in candidate-commits.txt; no production change landed.
Receipt commit: the commit containing this result.
Tetragon named cohort: accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
Ten new and nineteen prior boundary checks passed.
One diagnostic capture of B at 49853da477: 701,680 visits; 1,381 distinct instructions; B42602, processed 16,777,217, frame 504 B.
Hot sites B45391/B45393-45402 at P234d: 2,463 visits each where recorded; metadata differs only in cells 8 and 9 (tags 0/9).
P2248 index reaches from P21ac -> P21fd (&15) -> P2200/P2203 (<10): RCX 0..9, effective map offsets 32..68, already proven at B42600.
B42602 loads fp-328: constant 6 or unsigned 32-bit interval; the indexed map read itself has the correct bound.
Candidate dd703250fe: generation exit 0, bsame different, instruction slots 85,342 -> 67,129; frame 504 B rounded 512 B.
One new ordinary load: claim reserved, refused at B34467/P230a after 16,777,217 processed; verdict add succeeded.
Saved stack: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit49-20261206T013608Z.
Worktree and compiler scratch removed; full diagnostic state log compressed; no task jobs running.
Next: restore this ten-commit stack, take dd703250fe B's first diagnostic capture (ordinary refusal already indexed), trace P230a/B34467 and reaching writes to frame cells 8/9 at P227b/P230a and P234d/P2355 joins, specialize only source-proven metadata operations within 512 B, regenerate, bsame, claim/load only a different B once.
Blocker: processing-limit refusal remains; no infrastructure blocker.
