Candidate12eece1317 Index direct frame stores during lifetime reconstruction (unlanded, atopbb86134342 in xframe81).
56 focused tests pass; 1,000 generated CFGs match bb86134342 exactly.
xframe81 measurement exit124 after780s. A45s traceback identifies repeated instruction matching in definitions at line1552. Direct stores are now indexed once.
Retained peak:95 cells,59 full/36 low halves,616 live byte lanes; bb195123 index170, cell308 reload. Prior frame792 B, rounded chain800 B. All peak cells named in instruction-evidence.json.
Tetragon named0/33 ->0/33; application68/116 ->68/116.
Tracee named0/19 ->0/19; application132/165 ->132/165.
Claims/loads/verdicts/landings:0/0/0/0.
Measurement PID359011, timeout near02:43:12 UTC; /workspaces/kprog-raw/xframe82/measure.exit, measurement.json, rematerialization.json and peak.json.
Earlier generation PID299682 remains on loadedbb86134342, timeout near04:22 UTC; /workspaces/kprog-raw/xframe81/generation.exit, bsame.log, generated-measurement.json.
xframe79 generationPID266637 timeout near03:54 UTC. Worktree /var/tmp/kprog-worktrees/kprog-xframe81 deadline05:14 UTC.
Exact next: consume indexed measurement; on timeout instrument the active phase and share CFG reaching information; on completion name the new peak cells and continue reconstruction if rounded chain>512. Consume prior generation comparisons when complete; then generate12eece1317, compare B, claim only different B with chain<=512, load once on exit1 and add the verdict. Land xframe81 on named gains; otherwise save/drop beforeTTL.
Blockers: candidate layout/full-B comparison pending; retained chain800 B exceeds512. Receipt hash follows in final.
