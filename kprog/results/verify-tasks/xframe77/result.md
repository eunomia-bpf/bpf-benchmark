Production candidate 432a897162 Shorten packed scalar lifetimes with per-half control-flow proofs.
Test/evidence candidate 6dc8899e68 Check packed scalar values through both control-flow join paths.
Restored candidates: 2a45acf049, f79841fe82, f3d5d92434, 10d749181d (unlanded).
32 focused tests pass, including 32 scalar-value comparisons.
Cells334/321/318/316: four entry stores and 2/3/2/4 preserve reloads removed under source-half proofs.
Half-only frame 808 -> 808 B; rounded chain 832 -> 832 B. Combined predecessor frame 800 -> 800 B; rounded chain 800 -> 800 B.
Measured cause: all 101 private frame declarations survive, including these four eight-byte cells; the PEI allocation remains unchanged.
Tetragon named 0/33 -> 0/33; retained application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; retained application 132/165 -> 132/165.
Claims/loads/new verdicts/landings: 0/0/0/0.
Running xframe77 group233366, driver233369; outputs /workspaces/kprog-raw/xframe77/{generation.exit,bsame.log,measurement.json,measurement.finished}.
Expected completion time is not established; generation timeout plus capture approximately 2026-12-06 03:30 UTC. Worktree expires 04:23:00 UTC.
xframe75 driver132961/shaping203059 still runs; worktree expires 02:43:46 UTC.
Exact next: consume completed xframe75 comparison/measurement first, then xframe77 generation/bsame/complete allocation. Claim/load changed B once only if rounded chain <=512; land only on named gain. Otherwise save/drop before TTL and connect the proven packed-half lifetimes to private frame storage reuse, beginning with allocation-evidence.json.
Blockers: complete candidate generation and comparison are pending; focused chain remains 288 B over512.
