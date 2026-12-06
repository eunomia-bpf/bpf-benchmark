Production commits saved without landing:
- bd0059156a Restore indexed lowering for full-count subtraction work (1289 additions, 39 deletions including restoration freeze rows).
- e9d4d65fb2 Separate full-count subtraction from the masked word advance (74 production additions, 1 deletion; 2 freeze-row additions).
Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
Two representative generations; one ordinary load; second representative retained the same B/context verdict. Frames 504 B, rounded to 512 B. 19 premise checks and 104676 arithmetic cases passed.
Candidate e9d4d65fb2 B was refused at B35105 (OR R1,R2), 16777217 processed instructions, P0x227f store ESI to rsp+0x40. Its first diagnostic remains available.
Exact next step: restore e9d4d65fb2; take its first diagnostic with the xlsframe13 runner; measure R1/R2 and frame-cell metadata at P0x227f; make a source-proven lowering change; generate, compare, claim/load each different B once, land on an acceptance gain, then cover the other twelve.
Blocker: processing-limit refusal; no acceptance gain. No background jobs remain. Raw output: /workspaces/kprog-raw/xtetlimit74/.

Saved stack: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit74-20261206T065042Z. Task worktree removed.
