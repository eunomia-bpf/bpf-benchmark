Production commit (restoration, saved without landing): d8ec883ddd Restore indexed lowering for shift-state diagnosis.
Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
Measured-cause endpoint completed: one diagnostic of retained B at 9bf06ba4e8; zero ordinary loads and zero regenerations.
B36454: 16,777,217 processed instructions, frame 512 B. Capture: 899,276 visits; B36454 visited 3,302 times.
fp-376 contains the original P0x21b5 EBX count. Inputs 0, 1, 2, 3 and 4..0xffffffff produce five shifted classes 0, 4, 8, 12 and the broad aligned interval. The split precedes the shift.
P0x21d4 caps EAX, not EBX. Capping EBX changes P0x237c's full subtraction (count 5: 20 versus 16). The equivalent bound-before-shift identity passes 863,040 arithmetic cases but preserves the constant classes; no candidate based on it was generated.
Exact next step: restore d8ec883ddd or 9bf06ba4e8; fold P0x2379's shift into P0x237c's full EBP subtraction and compute P0x237e..P0x2387's masked advance separately, after proving CFG/register/flag premises. Generate two representatives, compare with bsame.py, claim/load/add each changed B once, then land on an acceptance gain and cover the other twelve.
Blocker: processing-limit refusal; no acceptance gain. Retained B has already had its one diagnostic. No background jobs remain. Raw outputs: /workspaces/kprog-raw/xtetlimit73/.

Worktree record: f9ab6dab91 Record original-count classes at the shift consumer.
Saved stack: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit73-20261206T063631Z. Worktree removal completed.
