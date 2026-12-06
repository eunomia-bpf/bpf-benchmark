Production candidate a9707fb881 Track initialized and live frame halves independently (unlanded).
Restored xframe78 predecessor candidates through 827d9fab14; no production landing.
46 focused tests pass: allocation14, frame10, comparison14, packed-half8.
Compiler-input diagnostic: 131-cell clique944 B, no missing observed-half definitions; cell246 reads482 and cell264 reads7, both missing0.
This is the xframe78 pre-packing input phase; packed focus allocation/measurement is still active.
Rebuilt cleaned predecessor packed intermediate from 76e3eae542 in196.719 s; four half-lifetime proofs succeed.
xframe75 generation at b1980958e8 ended timeout7200 s, exit1; no comparison, measurement or load.
Tetragon named0/33 ->0/33; application68/116 ->68/116.
Tracee named0/19 ->0/19; application132/165 ->132/165.
Claims/loads/new verdicts/landings0/0/0/0; full comparison and rounded chain pending.
Active focused group265234/driver265236; full generation group266634/driver266637.
Focus outputs: /workspaces/kprog-raw/xframe79/{focus.exit,focused-reuse.json,focused-measurement.json}; exact completion unestablished.
Generation outputs: /workspaces/kprog-raw/xframe79/{generation.exit,bsame.log,measurement.json,measurement.finished}; timeout boundary near03:54:08Z.
Predecessor xframe77 driver233369 and xframe78 driver247682 remain active.
Task worktree /var/tmp/kprog-worktrees/kprog-xframe79 expires2026-12-06T04:50:10Z; generation still needs its source.
Exact next: consume completed predecessor comparisons/measurements; finish packed focus and run /workspaces/kprog-raw/xframe79/allocation.py on combined.packed.mir. Record clique cells and instruction evidence, then consume candidate generation/bsame/frame. Claim/load only changed B with rounded chain<=512; land on named gain, otherwise save/drop before TTL. Keep every verdict.
Blocker: packed and full-generation measurements remain in progress; last retained packed chain800 B.
