Production candidate fed338c3e7 Reconstruct signed greater-than spills from preserved operands (unlanded;56 additions/22 deletions production,50 test additions,2 evidence rows).
Restored predecessor candidates:226d36b4f3,3f946df7a1,5f29db8ea6,34b89f7dbe,51abe325d4,53b5254a75,7a59367089,42d71c6907.
86 focused tests pass;1,600 CFGs/22,400 scalar executions have zero differences.
Predecessor measured frame704 ->672 B;rounded chain704 ->672 B;44 reconstructed predicate lifetimes.
Tetragon named0/33 ->0/33;application68/116 ->68/116.
Tracee named0/19 ->0/19;application132/165 ->132/165.
New completed comparisons/claims/loads/verdicts/landings:0/0/0/0/0.
Predecessor generation9665d70b0e exited1 with FileNotFoundError for its temporary generated directory;no new B or verdict.
Candidate measurement PID437117: /workspaces/kprog-raw/xframe87/measurement.json,peak.json,normalizations.json,measure.exit;expected by04:08 UTC.
Candidate generation PID437310: /workspaces/kprog-raw/xframe87/generation.exit,bsame.log,generated-measurement.json;expected by04:18 UTC.
Predecessor peak PID437912: /workspaces/kprog-raw/xframe87/predecessor-peak.json,predecessor-peak.exit;expected by03:54 UTC.
Candidate source and verification commit fed338c3e7;worktree xframe87 deadline06:44 UTC;all9 candidate commits saved under /workspaces/kprog-raw/xframe87/preserved-commits/.
xframe86 saved/dropped after its jobs. xframe81 remains used by predecessor generation299682,373483,387389,404605;save/drop after their exit,before05:14 UTC.
Exact next:read candidate measurement and both peak reports;name peak cells and compare JSGT reconstructions with predecessor44. If chain>512 B,inspect remaining JEQ cells273/302 and their preserved shifted operands,or remaining peak scalar lifetimes. Read candidate generation/bsame/layout outputs. A different B with rounded chain<=512 gets request context and vindex claim;reserved(exit1) loads once and adds verdict;retained(exit0)/busy(exit3) skip. Land named gains with wt.sh;otherwise save/drop xframe87 after jobs.
Blocker:latest completed rounded chain672 B;candidate layout and generation pending. Only running jobs remain.
