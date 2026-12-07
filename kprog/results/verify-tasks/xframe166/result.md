xframe166 implemented the direct dead-cell lowering; measurement is running.
Candidate commits (not landed):
492b7540b3 Recover retained compiler lowering for fp-360 native value proof.
a2c4a865e1 Retire unread native RSI values at proven control-flow joins.
6d789e5e7a Retire dead private frame cells before native stack-SP branches.

Evidence: B331590 loads SP from fp-360 into R8; B331593 branches on R8.
Both successors fully overwrite fp-360 before reading it or making a call
(B331604/B331888, eleven instructions). Retiring that dead cell preserves
SP and live bytes. Native RSI lifetime proof also finds no read before
five full overwrites. Eighteen focused tests passed.

Counts before -> after, supplied snapshot; no new census/verdict yet:
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Running pipeline PID 1021208; generation PID 1021211 at last inspection.
Raw: /workspaces/kprog-raw/xframe166/. Expected finish 03:30-03:40Z.
Worktree: /var/tmp/kprog-worktrees/kprog-xframe166; keep until consumed.
Driver performs bsame, claim, one changed/reserved load, indexed add;
a processing-limit refusal gets its permitted diagnostic and visit analysis.
No claim or load existed at the last inspection. RSI-only exploratory
generation was stopped before a claim/load; its raw logs are preserved.

Exact next step: consume generation.exit/load.json, then measured-branch.json
for loop B543, mapped line5797 and branch entries. Inspect emitted dead-cell
stores and <=512-byte rounded chain. On representative gain process only
remaining refused named requests and land; otherwise record verdict/cause
and wt.sh drop xframe166. Do not repeat indexed loads. No semantic blocker;
generation, measurement, and landing-or-drop remain.
Receipt: kprog/results/verify-tasks/xframe166/README.md.
