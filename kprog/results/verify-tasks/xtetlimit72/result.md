Production commits (saved, not landed):
1208afe2be Restore measured Boolean-fold lowering for state analysis.
9bf06ba4e8 Use complemented results in packed Boolean folds (5 additions, 5 deletions in production beyond restoration).
Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
The one diagnostic of 54198bc82b is complete and compressed: 834,623 visits, B37904 visited 1,296 times. OR and AND packed states are 0..1 and 2..3; their P sources and counts are in the receipt. Both modes preserve the source result in the 590,496 transition check.
Generation at 9bf06ba4e8 completed; bsame different; one reserved first load is indexed refused at B36454 after 16,777,217 processed instructions. Frame 512 B, rounded 512 B. Instructions 68,521 -> 68,542; conditional jumps 13,940 unchanged. Verification identity is in verify-identity.json.
No background jobs remain. Raw evidence stays at /workspaces/kprog-raw/xtetlimit72; compiler scratch is absent.
Exact next step: restore 9bf06ba4e8. Trace fp-376 loaded at B36453 and the interval states of B36454's 32-bit left shift by 2 (x86_shift_result.h:11; nearby source branch P0x2373). This changed B has no diagnostic yet. Keep its indexed refusal; take its one diagnostic rather than an ordinary reload.
Blocker to landing: processing-limit refusal; no acceptance gain. The worktree is saved and removed.

Worktree records: 4ad0a2911a Record Boolean-fold state evidence and candidate refusal; a0914fda1d Retain diagnostic and generated-program evidence archives.
Saved stack: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit72-20261206T062416Z. Worktree removal completed.
