Production candidate 6ce2a41caae9212eadb0af28670eb81e014be3b1 Reconstruct predicate lifetimes in mixed-width frame cells (unlanded; 6 additions/3 deletions production,34 test additions,2 evidence rows).
Restored ten predecessor candidates through 459c3291af; all eleven candidate patches preserved at /workspaces/kprog-raw/xframe89/preserved-commits/.
96 focused tests pass;2,400 mixed-width CFGs/45,600 scalar executions have zero differences.
Completed predecessor at 01309f4fac: frame632 B,rounded chain640 B,peak77 cells at bb192927,index10.
Measured cause: equality cells274,275,276,265,267,284,285 have unrelated full-width lifetimes; the old whole-cell width guard skips these cells. instruction-evidence.json records exact stores,operand definition and unrelated full-width references.
New pass checks every read reached by each selected store pair and retains unrelated stores/reads; wider or dead reads reached by that pair still prevent reconstruction.
Tetragon named0/33 ->0/33;application68/116 ->68/116.
Tracee named0/19 ->0/19;application132/165 ->132/165.
Completed new comparisons/claims/loads/verdicts/landings:0/0/0/0/0.
Measurement PID474201: /workspaces/kprog-raw/xframe89/measurement.json,peak.json,normalizations.json,measure.exit;expected04:44 UTC.
Generation PID474202: /workspaces/kprog-raw/xframe89/generation.exit,bsame.log,generated-measurement.json;expected04:54 UTC(timeout1800s),then layout summary.
Predecessor xframe88 generation PID452385 still has no generation.exit;expected04:33 UTC. xframe87 generation exited124.
Source and verification commit 6ce2a41caae9212eadb0af28670eb81e014be3b1;worktree /var/tmp/kprog-worktrees/kprog-xframe89;deadline07:21 UTC.
Exact next:read xframe88 and xframe89 generation exits/comparisons/layouts plus xframe89 measurement/peak. If chain>512 B,select remaining peak lifetimes using their instruction evidence. For a changed B with chain<=512 B,construct request context and claim;reserved(exit1) permits one load and add,retained(exit0)/busy(exit3) skip. Land with wt.sh on named acceptance gains. Save/drop finished task worktrees after jobs finish;keep patches and logs. Delete compiler scratch after the consuming step finishes.
Blocker:latest completed chain640 B;candidate measurement and generation run. Only running jobs remain.
