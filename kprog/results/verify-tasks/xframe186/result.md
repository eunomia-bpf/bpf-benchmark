xframe186: native stack LEA known bits preserved; first candidate verdict pending.

Unlanded production commits in the task worktree:
6ae8357ea1 — Preserve zero-extended ALU32 values in private spill webs
e957b3d3e5 — Release completed scalar layout analysis tables before demand propagation
285dd1eb2a — Remove unread private spill components before frame placement
a37a53fdeb — Rematerialize native copy-count known bits after private storage
b7833fd6c2 — Preserve native stack address bits at LEA consumers

B at c03109b5e3: refused B32906 / P0x166e, 63,397 processed.
B at 9ad9266375: refused B37671 / P0x154e, 63,430 processed.
Its frame is 472 B, rounded chain 480 B; bsame different, one load,
claim reserved and verdict durably added. That completed load was not repeated.
P0x154e is LEA RSI,[RSP+4]. Native SP origins are -184 and -168;
B37667 retains unrestricted signed upper bits, and B37671 adds that
value to private stack map base+408. Instruction evidence is recorded.
The candidate reconstructs fixed SP bits while keeping the runtime varying
bits; native offsets -180 and -164, stack tag and flags are preserved.
Five focused tests, six copy-count tests, nine private-store cases and
12 fixed-stack tests passed, including compiled native-value comparisons.

Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
Counts retain the supplied snapshot; no census and no new candidate verdict.

Pipeline PID 1449047; generation PID 1449049, started 2026-12-07T10:59:05Z.
Expected finish approximately 2026-12-07T11:15Z.
Raw outputs: /workspaces/kprog-raw/xframe186/.
Worktree: /var/tmp/kprog-worktrees/kprog-xframe186; TTL before 13:56Z.
Next: read generation.exit, load.exit, load.json and candidate-layout.json;
the driver already compares with 9ad9266375 using bsame and claims/loads
changed B once. On named gain land with wt.sh land xframe186; on refusal
record the first instruction/P mapping/processed count, then save/drop.
Preserve completed comparisons, claims and loads without repetition.
Blocker: generation and first candidate verdict pending.
