xframe176 completed the xframe175 verdict and implemented proved-width spill reloads.

B generated at 6f264f092077494710b2de08d44aaf8aae188158 differs from xframe174.
Its indexed load refused at B61083, P 0x2d8, after 74,539 processed
instructions; frame and rounded call chain are 448 B. The preceding B at
e938147f93 refused at B48955, P 0x1490, after 16,777,217 processed
instructions with a 448 B frame. The earlier verdicts remain recorded.
This session ran vlog.py and made zero repeated claims or loads for those B.
The native operation is ANDN RCX,RCX,[R14+RDX+0x90]. At B61057 a full-width
reload of fp-352 produces scalar() from the checker cell 0000mmmm before
B61083 adds the native scalar offset to a map-value pointer. Instruction
mapping is retained in instruction-evidence.json. P 0x1490 is no longer the
first refusal, so this session starts no whole-run capture.
The xframe175 worktree was saved/dropped at
/workspaces/kprog-raw/worktrees-saved/kprog-xframe175-20261207T054540Z/.
Its scratch logs/JSON/command records were archived before scratch cleanup.

Candidate 4b9ee7cc88 Reload private zero-extended spills with their proved value width (unlanded).
It recovers 6f264f0920 and adds a 77-line lowering change. A forward must-u32
analysis intersects facts at joins, starts entry without facts even on a
backedge, and forgets a cell on an unknown full-width store. A full-width
reload becomes LDW32 only when every incoming path proves its upper half
zero. Split stores keep all eight initialized bytes and the frame allocation.
Addressed, partial, volatile and atomic cells keep their previous lowering.
Native values and semantics are preserved; the standard checker is unchanged.
Design sentence: 受保护的 service 把忠实解释器 I 特化到 P.
Five current freeze evidence rows accompany the recovered production paths.

Checks pass: 16 focused CFG cases; 70 byte/value equivalence cases; LLVM MIR
parser. Retained-MIR integration preserves 247 exact split stores and lowers
94 proved-u32 reloads. This includes slot 255 at source line 646, the native
operation of the recorded refusal. Consumed integration MIR was removed.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Pipeline PID 1197627 started 2026-12-07T05:45Z.
Generation uses CPUs 16-19 under a 6 GB virtual-memory limit. The driver
runs guest loads outside that limit, compares with the retained xframe175 B,
and stops on same, retained or busy. A reserved different B gets one load,
durable index add and vlog.py. Only request post-0s9h2j is generated.
Raw output: /workspaces/kprog-raw/xframe176/.
Expected generation finish about 05:54Z; first load finish about 05:57Z.
Worktree /var/tmp/kprog-worktrees/kprog-xframe176 remains for that pipeline;
TTL ends about 08:43Z. No production change has landed; no candidate verdict
yet exists. The session ends while the job runs, following the no-wait rule.

Exact next step: read generation.exit and load.exit/load.json once.
Do not repeat an indexed comparison, claim or load. On a named gain land
with wt.sh land xframe176 and record the landed source identity. On refusal,
record its first B index, P mapping, processed count and frame next to B61083,
then save/drop xframe176 and use the measured instruction for the next
semantics-preserving lowering change. On generation error finish only that
missing step. Preserve raw evidence and remove compiler scratch after mapping.
Blocker: candidate generation/verdict pending; PID 1197627 owns that step.
