Commits:
49853da477 Select x86 numeric stack cells from finite native loop indices (saved candidate, unlanded).
7a84ca9160 Record finite x86 native index bounds and candidate verification pipeline (receipt, pushed).
Eight restored prerequisites are listed in candidate-commits.txt.
Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
Nineteen proof/arithmetic/cell-selection boundary checks passed.
Generation exit 0; bsame different; frame 504 B rounded 512 B.
One new ordinary load; claim reserved, refused verdict durably added.
B at 49853da477 refused at B42602 after 16,777,217 processed instructions.
B42602 maps to P0x2248: mov edx,DWORD PTR [r14+rcx*4+0x20].
P1d30 numeric dispatch narrowed to words 8,9 from RBX indices 0,4,8,12.
No production change landed. Candidate stack saved at /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit48-20261206T012122Z.
Worktree removed, rebuildable scratch removed, no task jobs running.
Next: restore saved stack; take one diagnostic capture of indexed B at 49853da477, analyze B42602/P0x2248 reaching definitions/interval states, then implement the measured lowering change. Ordinary load already indexed; do not repeat it.
Blocker: processing-limit refusal remains; no infrastructure blocker.
