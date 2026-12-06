Production commits landed: none. Candidate 92dcc3c834 Preserve scalar frame words through indexed partial stores (30 insertions, 14 deletions) is saved with eleven restored predecessors.
Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
Completed: proved scalar words -216/-208 across scalar indexed partial writes; generated source enables P0x1d30 canonicalization for cells 8/9 and indices 0,4,8,12. Eight fact/index boundary checks and two transfer checks passed.
Generated B at 92dcc3c834 differs from retained B at 0d5f46f04a; one reserved claim, one load, refusal indexed and claim released. New B: 68,171 instructions, frame 504 B rounded 512 B, 16,777,217 processed, B32524/P0x20cb (native load offset -232). Retained B keeps its earlier B31921/P0x1d30 refusal.
Saved stack: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit53-20261206T021939Z. Worktree and scratch removed. No background jobs.
Next: restore the twelve-commit stack, inspect source/checker distinctions at B32524/P0x20cb offset -232 (once-per-B diagnostic capture if needed), prove source tag/address facts, and change only the measured representation before generation/bsame/claim/load.
Blocker: processing limit persists after source scalar-word proof; no named request gain, so no production landing.
