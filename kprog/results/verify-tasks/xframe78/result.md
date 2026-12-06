Production candidate 20fdda642a Allocate packed words across disjoint private frame lifetimes (unlanded).
40 focused tests pass; cell334 shares cell316.
Focused frame800 ->792 B; rounded chain800 ->800 B (288 B above512).
Measured cause: 98-cell clique784 B plus excluded cell0 eight bytes; whole-word graph minimum792 B.
31 cells are pinned by the full-word initialization proof; 1,941 read sites, including LDW32 cell246 bb732 index4, cell265 bb12 index3, cell262 bb158 index3.
Tetragon named0/33 ->0/33; application68/116 ->68/116.
Tracee named0/19 ->0/19; application132/165 ->132/165.
Claims/loads/new verdicts/landings0/0/0/0; full executable comparison pending.
Running xframe78 group247679/driver247682; outputs /workspaces/kprog-raw/xframe78/{generation.exit,bsame.log,measurement.json,measurement.finished}.
Generation timeout boundary ~2026-12-06T03:40:35Z; exact finish unestablished. Worktree deadline ~04:37Z.
xframe75 driver132961 and xframe77 group233366/driver233369 still run.
Exact next: consume completed predecessor comparisons/measurements, then xframe78 generation/bsame/frame. Claim/load only changed B with rounded chain<=512; land on named gain. Otherwise preserve/drop before TTL and track initialized/live low and high halves separately for the 31 pinned cells, starting cell246/264.
Blocker: rounded chain800 B; full generation is pending. All focused jobs finished.
