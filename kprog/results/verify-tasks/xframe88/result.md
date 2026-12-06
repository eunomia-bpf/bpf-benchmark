Production candidate 01309f4fac Reconstruct equality spills within individual frame lifetimes (unlanded;37 additions/17 deletions production,56 test additions,2 evidence rows).
Restored nine predecessor candidates through fed338c3e7;all ten candidates preserved under /workspaces/kprog-raw/xframe88/preserved-commits/.
92 focused tests pass;2,400 CFGs/45,600 scalar executions have zero differences.
Latest completed frame/rounded-chain672 B at predecessor candidate9665d70b0e;completed peak82 cells at bb192927,index10 (predecessor-peak.json).
Evidence:cell273 stores true at bb192913 and false at bb192914,JEQ_ri r9,22;preceding operand at bb192823 loads cell243,adds172,shifts3. New pass selects each complete diamond lifetime within reused cells and retains unrelated stores.
Tetragon named0/33 ->0/33;application68/116 ->68/116.
Tracee named0/19 ->0/19;application132/165 ->132/165.
New completed comparisons/claims/loads/verdicts/landings:0/0/0/0/0.
Measurement450504: /workspaces/kprog-raw/xframe88/measurement.json,peak.json,normalizations.json,measure.exit;expected04:22 UTC.
Generation452385: /workspaces/kprog-raw/xframe88/generation.exit,bsame.log,generated-measurement.json;expected04:33 UTC(timeout1800s).
Predecessor xframe87 measurement437117 and generation437310 still run;outputs at /workspaces/kprog-raw/xframe87/;expected04:08 and04:18 UTC. Predecessor peak437912 exited0.
Source and verification commit 01309f4fac1f2c0aeee2d2917b36ca10fd8727f7;worktree xframe88 deadline06:58 UTC. Keep xframe87 until its jobs exit;deadline06:44 UTC.
Exact next:read both candidates' measurement/peak and generation/bsame/layout outputs. Compare peak cells with predecessor82. If chain>512 B,select remaining peak lifetimes using measured instruction evidence. For changed B with rounded chain<=512 B,construct request context and run vindex claim:reserved(exit1) loads once and adds verdict;retained(exit0)/busy(exit3) skip. Land named gains with wt.sh;otherwise save/drop finished task worktrees. Do not regenerate retained accepted requests.
Blocker:latest completed chain672 B;candidate measurements and generation still run. Only running jobs remain.
