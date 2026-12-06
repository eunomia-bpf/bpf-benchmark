No production change landed. Restored candidates saved and removed: 3e27a45bb0, 7a26747542, 65c0d9a9b2 (originals 46550d0eb4, fbe5099f4f, 66ea17e4a5).
Tracee post-LSEu4v: before 0 accepted / 1 refused; after 0 accepted / 1 refused. One changed diagnostic B loaded once and indexed.
Five-cell B: first refusal B136784 / bb.30112 / P0xf55, 8513 processed; arithmetic right shift of event_data_map pointer after W6 tag check. Entry 488 B, helper 16 B, rounded chain 544 B.
Measured cause: byte6 and payload1295 share one reaching store at bb.29658; the fifth mirror advances beyond bb.30110, but W6 still reaches the later check through map-backed scalar storage, separately from the byte replica used earlier.
Next: preserve the W6 tag/value relation across bb.30107 through the helper and bb.30111; recover at least 8 entry-frame bytes or reduce discriminator lifetimes; integrate dataflow-selected layout into frame_allocation; generate with gen.py, bsame, claim/load only changed unindexed B, and land on gain.
Blockers: remaining tag/value correlation; 544 B rounded chain; experimental layout not integrated into production generation. No genuine source semantic rejection established.
No background jobs or pending claims. Worktree saved: /workspaces/kprog-raw/worktrees-saved/kprog-xlsframe66-20261206T061958Z.
Receipt: kprog/results/verify-tasks/xlsframe66/README.md. Raw: /workspaces/kprog-raw/xlsframe66/.
