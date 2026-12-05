Step complete: generation and layout exit 0 at candidate 76e3eae542; bsame reports different.
post-0s9h2j frame 808 -> 808 bytes; rounded chain 832 -> 832 bytes (limit 512).
101 final cells, each 8 bytes; deepest offsets -808, -800, -792, -784, -776, -768.
Cell 98 has a 32-bit store at bb.190472 index 3 and a 64-bit load at bb.195123 index 243; frame-cells.json records the evidence.
Tetragon named 0/33 -> 0/33; retained application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; retained application 132/165 -> 132/165.
No claims, loads, new verdicts or landings; 14 predecessor focused tests pass.
Candidates 765b40e747, 3849fe12a4, a101414dc1, 9699135a15, 76e3eae542 saved and unlanded.
Saved /workspaces/kprog-raw/worktrees-saved/kprog-xframe73-20261205T234020Z; worktree removed.
No background jobs remain. Generation and comparison outputs remain in /workspaces/kprog-raw/xframe73/.
Exact next step: restore saved candidates in a fresh task worktree; trace full-width reaching definitions of final cell 98 (-792), then cell 95 (-768), and reduce a proven lifetime; generate post-0s9h2j, compare against this candidate B, and claim/load once only if changed B's rounded chain is <=512 bytes.
Blocker to load/landing: measured rounded chain remains 320 bytes above the standard bound.
