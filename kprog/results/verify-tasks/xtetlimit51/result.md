Production changes: none; eleven predecessor commits restored for source analysis, then saved and dropped.
Tetragon: accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
Retained B at 0d5f46f04a: B31921/P0x1d30; processed 16,777,217; frame 504 B rounded 512 B.
Source indices 0,4,8,12 address frame cells 8/9. The incoming source cell_tags is empty and scalar_word_known=0; no additional scalar-word assumption was made.
One diagnostic capture is running: wrapper PID 269831, qemu PID 269875; automatic analysis/compression PID 276436; expected near 2026-12-06T02:10Z.
Outputs: /workspaces/kprog-raw/xtetlimit51/diagnostic/histogram.json, diagnostic/diagnostic-summary.json, indexed-store-states.json, capture-identity.json, analysis.exit and diagnostic/full-state.log.gz.
Saved stack: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit51-20261206T020220Z. No task worktree or generation scratch remains.
Next: read completed instruction-domain evidence at B31917..31925 and distinguish cells 8/9 representative/tag splits against the four indices. Restore the saved stack for a source-proven lowering change, generate, bsame against 0d5f46f04a B, claim/load changed B once, land if named requests gain.
Blocker: compiler processing limit; capture is still running. No new B was generated or ordinarily loaded in this session.
