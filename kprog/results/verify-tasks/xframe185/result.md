xframe185: native copy-tail bound traced and candidate implemented; first verdict pending.

Unlanded candidate commits:
95a7574622 — Preserve zero-extended ALU32 values in private spill webs (restored 3bce217126)
9358b9e05f — Release completed scalar layout analysis tables before demand propagation (restored 901d8c235a)
de16933977 — Remove unread private spill components before frame placement (restored c03109b5e3)
9ad9266375 — Rematerialize native copy-count known bits after private storage

Measured cause: native P0x13cb establishes count 0..4095; B32153 stores it
at private map offset 136; B32311 reloads unrestricted u32. At B32906 /
P0x166e, retained c03109b5e3 B is refused after 63,397 processed, frame 472 B,
rounded chain 480 B, offset 0..4294967294. Old verdict retained.
Candidate restores proven native known bits at aligned and tail consumers.
Six focused tests, nine inherited tests and the BPF assembly check passed.

Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
Counts are supplied snapshot, no census and no completed new verdict.

Pipeline PID 1430687; generation PID(s) 1430688; expected finish near
2026-12-07T10:53Z. Raw output: /workspaces/kprog-raw/xframe185/.
Worktree /var/tmp/kprog-worktrees/kprog-xframe185, TTL before 13:29Z.
Exact next step: inspect generation.exit/load.exit/load.json and layout;
driver already compares with c03109b5e3 and claims/loads each changed B once.
Land with wt.sh land xframe185 on named gain; otherwise record the new
instruction evidence and save/drop. Never repeat completed steps.
Blocker: generation and first candidate verdict pending.
Receipt: kprog/results/verify-tasks/xframe185/README.md.
