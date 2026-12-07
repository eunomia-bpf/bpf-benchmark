xframe173 completed the xframe172 result and implemented the next private-spill lifetime candidate.

xframe172 generated B at 13fdc93443f275b7c95b89b97cef972dd14ac9ee.
bsame.py reports it identical to the retained 632b88c3a4 B. Its refusal is
retained: B49051, native P 0x146c, 16,777,217 processed instructions,
448 B frame. There were zero additional claims or checker loads.
vlog.py summarized the retained log. The xframe172 worktree was saved and
dropped at /workspaces/kprog-raw/worktrees-saved/kprog-xframe172-20261207T045400Z/.

The next value is fp-424: 2,773 forms in the retained suffix at B49057.
Executable CFG traversal finds no read of that spill before its full-width
overwrite at B49068 (12 visited instructions). The corresponding native
instruction is P 0x1490, mov DWORD PTR [rsp+0x4],r12d; its lowering dispatches
on the native stack pointer. instruction-evidence.json records the mapping.

Candidate d1b4716e225e62b19ab30405cf6feef4ba80c7a1 Retire dead private spills on incoming native dispatch edges (unlanded).
The candidate recovers the retained lowering and adds 46 lines that split
incoming backward layout edges to native stack-dispatch blocks. A cell is
cleared only when byte liveness proves all eight bytes dead at target entry.
Addressed or unrecognized cells are excluded. The other successor keeps its
original contents, and branches keep their original register operands.
No native read, write, condition, value interval, or type is changed.
Design sentence: 受保护的 service 把忠实解释器 I 特化到 P.
Freeze evidence rows accompany the six recovered production paths.

Focused checks pass: live successor, dead successor, partial-byte read,
addressed storage, shared successor, incoming-edge isolation; 30 interpreted
original/transformed outcomes match. The full retained-MIR integration
check passes: four incoming edges to block 33690 retire dead cells,
including slot 266 (fp-424), and all successor blocks exist.
The result is recorded in integration-tests.json. Its process has finished.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Pipeline PID 1148538 began 2026-12-07T04:52:41Z. Generation uses the task
worktree on CPUs 16-19 with a 6 GB virtual-memory limit. The load driver
runs outside that limit, compares with xframe172 using bsame.py, and claims
only different B. Claim retained/busy skips the load; reserved permits one
load followed by durable index add and vlog.py. Raw output:
/workspaces/kprog-raw/xframe173/. Generation is expected about 05:01Z and
its first load, when needed, about 05:05Z. No candidate verdict exists yet.
Worktree /var/tmp/kprog-worktrees/kprog-xframe173 remains for the pipeline;
its TTL ends approximately 07:48Z. No production change has landed.

Exact next step: read generation.exit and
load.exit/load.json once. Do not repeat a comparison-retained load or claim.
On a named gain, land with wt.sh land xframe173 and update the receipt with
the landed hash and verdict. On same B, retain the refusal without loading.
On a changed refused B, record its first refusal, P mapping, processed count
and frame next to B49051 / 16,777,217, then save/drop xframe173. Remove
compiler intermediates only after mapping is finished (actual
scratch path /var/tmp/kprog-tmp/xframe173; xframe172 scratch also remains
until cleanup after the candidate step). Keep raw evidence and logs.
Blocker: candidate generation/verdict pending.
