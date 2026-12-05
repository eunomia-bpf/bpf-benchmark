Production candidates (unlanded):
113ab68ea9 Preserve comparison snapshots across mixed-width spill lifetimes (restores five predecessor candidates).
747e8c478e Reconstruct independent full-width spill lifetimes from stable frame roots.
dc888c90a0 Keep frame stores when a source register crosses a call clobber.
b1980958e8 Expose reconstructed mixed-width cells to scalar storage packing.
24 focused tests pass (14 comparison, 10 lifetime).
Cell319 alone: frame 808 -> 808, rounded chain 832 -> 832.
Cells319+314: frame 808 -> 800, rounded chain 832 -> 800; 3 stores removed, 18 full-width reads reconstructed.
Tetragon named 0/33 -> 0/33; retained application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; retained application 132/165 -> 132/165.
Zero claims, loads, new verdicts or landings.
Generation from b1980958e8 is running: process group 132959, Python driver 132961; expected finish 2026-12-06 00:20 UTC.
Outputs: /workspaces/kprog-raw/xframe75/{generation.exit,bsame.log,measurement.json,measurement.finished}.
Task worktree remains /var/tmp/kprog-worktrees/kprog-xframe75; TTL ends 2026-12-06 02:43:46 UTC.
Exact next step: consume completed generation and bsame comparison; claim/load a changed B once only when rounded chain <=512; land only on a named gain, otherwise record frame and save/drop worktree. Then trace the next deepest surviving cell (initial zero-store evidence exists for original334/321/318/316).
Blocker: complete candidate B and frame are pending; focused layout remains 288 bytes above the standard chain bound.
