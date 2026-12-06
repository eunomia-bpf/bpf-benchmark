Candidate bb86134342 Reconstruct independent full-width frame lifetimes (unlanded; includes prerequisites through701b4ef19d).
52 focused tests pass. Retained peak:95 cells,59 full/36 low halves,616 live byte lanes; every live byte has a definition. Prior frame792 B; rounded chain800 B.
All95 cells classified with instruction evidence. Cell277 reaches peak from frame243+224; the candidate applies unchanged-root lifetime reconstruction to ordinary full-width spills.
Tetragon named0/33 ->0/33; application68/116 ->68/116.
Tracee named0/19 ->0/19; application132/165 ->132/165.
New claims/loads/verdicts/landings:0/0/0/0.
Background measurement wrapper PID294168; expected timeout near02:31 UTC; /workspaces/kprog-raw/xframe81/measurement.json and measure.exit.
Background generation wrapper PID299682; expected timeout near04:22 UTC; /workspaces/kprog-raw/xframe81/generation.exit, bsame.log, generated-measurement.json, measurement.finished.
Predecessor xframe79 driver266637 remains active; timeout near03:54 UTC; read its bsame first when it exits.
Worktree /var/tmp/kprog-worktrees/kprog-xframe81 stays for the jobs; preserve/drop before05:14 UTC if no named gain. xframe79 deadline04:50 UTC remains its coordinator's responsibility.
Exact next: consume the measurement; record new peak/frame. Consume predecessor and own generation comparisons. Same B retains its verdict. For different B with rounded chain<=512, vindex claim and load once on exit1 only; exit0 retained or exit3 busy stops. Record verdict then land on a named gain; otherwise preserve/drop and continue from live-value evidence.
Blocker: candidate frame and full-B comparison pending; retained rounded chain800 B exceeds512 B.
