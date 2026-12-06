680ab8e3e4 Preserve masked frame lifetimes across aligned root updates (unlanded in xframe81;16 production additions/3 deletions,49 test additions,2 evidence rows).
61 focused tests pass;1,000 CFGs/9,000 semantic executions have zero differences.
post-0s9h2j:34 ->35 reconstructions;85 ->84 peak cells;712 B prior frame;frames [704]; rounded chain 704 B.
cell251 =root243 &7 at bb42 index10 now reconstructed at126 reads;bb105293 index5 adds -24 to root243 and preserves the three selected bits.
Remaining13 packed cells:22 reaching definitions;branches JEQ_ri3,JSGT_ri10,JSLT_ri9;each branch operand has one reaching definition (ADD_ri or SRA_ri).
Tetragon named0/33 ->0/33;application68/116 ->68/116.
Tracee named0/19 ->0/19;application132/165 ->132/165.
New comparisons/claims/loads/verdicts/landings:0/0/0/0/0.
Generation PID404605 expected by04:17 UTC;outputs /workspaces/kprog-raw/xframe85/generation.exit,bsame.log,generated-measurement.json,generate.log. Measurement PID401481 completed with exit0.
Predecessor generation PID387389 expected by04:03:29 UTC;others373483,299682,266637. Worktree xframe81 deadline05:14 UTC.
Exact next:read xframe85 and xframe84 generation/bsame/layout outputs;continue13 packed predicate cells from predicate-origins.json and predicate-operands.json when chain>512. Inspect signed predicate operands rooted in ADD_ri before extending reconstruction, then prove their preserved snapshots and intervals. Claim/load only different B with rounded chain<=512,add indexed verdict,and land named gains. Preserve/drop xframe81 before TTL.
Blocker:latest completed rounded-chain measurement704 B;full candidate generation remains running.
