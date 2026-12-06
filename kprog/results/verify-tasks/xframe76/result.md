Production changes: none in xframe76; existing xframe75 candidates remain unlanded: 113ab68ea9, 747e8c478e, dc888c90a0, b1980958e8.
Measured cause: original cells334/321/318/316 have 4/6/8/12 full-width reads; zero-only reads 0/0/0/0; entry-zero joins 2/3/2/2. Removing their entry stores needs a proof over several definitions; the current proof covers single definitions.
Focused predecessor frame 808 -> 800 B; rounded chain 832 -> 800 B. Full b1980958e8 frame pending.
Tetragon named 0/33 -> 0/33; retained application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; retained application 132/165 -> 132/165.
Claims/loads/new verdicts/landings: 0/0/0/0.
Running: xframe75 process group132959, driver132961, shaping203059. Completion estimate unknown (earlier 00:20 UTC estimate passed).
Outputs: /workspaces/kprog-raw/xframe75/{generation.exit,bsame.log,measurement.json,measurement.finished}.
Worktree /var/tmp/kprog-worktrees/kprog-xframe75 expires 2026-12-06 02:43:46 UTC; save/drop before expiry if no gain.
Exact next step: after driver132961 exits, consume comparison and complete frame; claim/load changed B only when rounded chain <=512, land xframe75 on a named gain. Otherwise record frame, save/drop, then prove packed halves separately across the recorded joins in a new task worktree.
Blockers: pending predecessor generation; next cells require a byte-level join proof, not entry-zero deletion.
