Production candidates (unlanded, xframe86 worktree):
2c89ffdf0e Reconstruct split-store predicates from preserved scalar operands.
d55461abfe Preserve volatile operands during predicate reconstruction.
9665d70b0e Retain volatile destination cells during operand replay.
Combined:120 production additions/7 deletions;82 test additions;2 freeze-open rows.
80 focused tests pass;1,000 CFGs/9,000 executions have zero scalar differences.
Tetragon named0/33 ->0/33;application68/116 ->68/116.
Tracee named0/19 ->0/19;application132/165 ->132/165.
Latest completed predecessor measurement:frame704 B;rounded chain704 B.
New comparisons/claims/loads/verdicts/landings:0/0/0/0/0.
Running operand-only measurement PID416767: /workspaces/kprog-raw/xframe86/measurement.json and measure.exit, timeout03:42:38Z.
Running split-store measurement PID419306: /workspaces/kprog-raw/xframe86/split/measurement.json and measure.exit, timeout03:45:30Z.
Running final generation PID422790,source9665d70b0e: /workspaces/kprog-raw/xframe86/generation.exit,bsame.log,generated-measurement.json;timeout about04:34Z.
Generation starts419307/421307 ended before B or checker verdict, to finish volatile-access preservation;records retained.
Predecessor generation404605 expected04:17Z;387389 expected04:03Z;source worktree xframe81 remains needed by these jobs.
Five predecessor commits are restored in xframe86 as ee64fce9f3,d843681856,704b301936,8a6c45ec0f,6c413a2f1b;patches also saved at /workspaces/kprog-raw/worktrees-saved/kprog-xframe81-xframe86-preserved/.
Exact next:read both measurement outputs and final generation/bsame/layout outputs. If chain>512 B, inspect split-store normalizations for original slots312/314/315/317 and continue JSGT_ri/JEQ_ri predicates with exact preserved operands. For different B with chain<=512,form its context,run vindex claim,load once only on reserved(exit1),and add the verdict;retained(exit0)/busy(exit3) skip. Land xframe86 with wt.sh only when named requests gain;otherwise save/drop. Once predecessors finish,wt.sh drop xframe81 before05:14Z. xframe86 deadline06:25Z.
Blocker:full generation and frame measurements remain running;no new completed B or checker verdict yet.
