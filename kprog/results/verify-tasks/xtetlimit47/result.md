Commits (saved candidates, unlanded):
0b11ca5f3df046acbe4ebfa7edd9e76ff479e0f1 Propagate exact incoming x86 frame offsets through memory moves
Seven restored prerequisite commits are listed in candidate-commits.txt.
Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
Capture exit 0; analysis exit 0; full-state.log.gz already compressed.
Captured hotspots: B39190-B39201/P0x1cfa, 1749 visits each; B39262/P0x1d08.
Numeric differences: EDI 5, 6 or unsigned 32-bit scalar at P0x1d1f; Boolean [0,1] at P0x1d29; metadata 32/64/96, native indices 4/8/12 and RSP-relative store offsets 68/72/76 at P0x1d30.
Generated one representative B at 0b11ca5f3d; bsame same (bf7ad9a5bf3df072454b6af6bf35c2821793f114ee4bf9f892a7069cf0438ed1).
The driver stopped before claim/load; vindex lookup reused retained refused verdict. New ordinary loads 0, new captures 0.
Fifteen Python boundary conditions and four C macro conditions passed.
No production change landed; source propagation yields identical B.
Saved candidates: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit47-20261206T004747Z
Task worktree removed; rebuildable task scratch removed. No task jobs running.
Next: restore saved candidates, trace RBX reaching definitions and saved-cell tags at P0x1d30, then specialize numeric representative dispatch from established native indexed-store bounds. Preserve pointer dispatch, invalidation, bytes and lifetime rules. Regenerate, compare, claim/load changed B once, land on gain.
Blocker: retained processing-limit refusal at B39262, 16,777,217 processed; frame 504 B rounded 512 B. No infrastructure blocker.
