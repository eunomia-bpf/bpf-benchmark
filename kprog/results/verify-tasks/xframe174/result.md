xframe174 completed the xframe173 verdict and implemented redundant private-spill clear elimination.

The B generated at d1b4716e225e62b19ab30405cf6feef4ba80c7a1 differs from xframe172.
It received exactly one indexed refusal: B49073, P 0x1490,
16,777,217 processed instructions, 448 B frame and 448 B rounded call chain.
vlog.py summarized the retained log; this session made no claim or load for it.
The native operation is mov DWORD PTR [rsp+0x4],r12d. B49073 is a full-width
zero store to compiler-private slot 259 (fp-376), before the native stack dispatch.
The xframe173 worktree was saved and dropped at
/workspaces/kprog-raw/worktrees-saved/kprog-xframe173-20261207T050901Z/.

Candidate e938147f934331dd26b9ed1734bc1a6e6e7713e6 Eliminate redundant private spill clears with must-zero dataflow (unlanded).
The candidate recovers the prior lowering and adds a 90-line forward must-zero
analysis. It removes a full-width clear only when every incoming executable
path already establishes all eight bytes zero. Nonzero or partial writes forget
the fact. Addressed cells and unrecognized or out-of-cell accesses are excluded.
The entry starts without facts even with a loop backedge; CFG joins intersect.
No native read, write, branch, interval, type, or stack allocation is changed.
Design sentence: 受保护的 service 把忠实解释器 I 特化到 P.
Current evidence rows accompany the five recovered production paths.

Checks: six CFG cases pass; 72 interpreted original/transformed outcomes match.
The previous liveness and edge-isolation checks pass (30 native outcomes).
Retained-MIR integration finds 583 redundant clears. Five are in block 33690,
including slot 259 at the prior processing-limit instruction.
Instruction evidence, focused tests and integration summary are in this receipt.
The predecessor compiler scratch was removed after its logs and JSON evidence
were preserved under each raw task directory in scratch-evidence.tar.gz.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Pipeline PID 1164841 began 2026-12-07T05:09:14.470890+00:00.
Generation uses xframe174 source on CPUs 16-19 with a 6 GB virtual-memory limit.
The load driver runs outside that limit, compares with the retained xframe173 B,
and stops on same, retained or busy. A reserved different B gets one checker
load followed by durable index add and vlog.py. The representative is request
post-0s9h2j; no accepted request or unrelated control is generated or loaded.
Raw output: /workspaces/kprog-raw/xframe174/.
Expected generation finish 2026-12-07T05:18:14.470890+00:00; expected first load finish 2026-12-07T05:20:14.470890+00:00.
Worktree: /var/tmp/kprog-worktrees/kprog-xframe174; TTL ends near 08:06Z.
No production change has landed and no xframe174 candidate verdict exists yet.

Exact next step: read generation.exit and load.exit/load.json once.
Do not repeat a retained comparison, claim, or load. On a named gain, land
xframe174 with wt.sh land xframe174 and record its landed commit and verdict.
On same B retain its indexed refusal. On a changed refused B record the first
refusal, P mapping, processed count and frame, then save/drop xframe174 and
use that measured instruction for the next semantics-preserving change.
Remove xframe174 compiler scratch after its needed mappings are recorded,
preserving raw logs and evidence. Read the candidate result before expanding
to the other named requests. Blocker: candidate generation/verdict pending.
