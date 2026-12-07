xframe175 completed the xframe174 verdict and implemented exact split-word private spills.

B generated at e938147f934331dd26b9ed1734bc1a6e6e7713e6 differs from xframe173.
Its one indexed load refused at B48955, P 0x1490, after 16,777,217 processed
instructions; frame and rounded call chain are 448 B. The preceding refusal
was B49073, P 0x1490, also 16,777,217 processed and 448 B. vlog.py summarized
the retained log; this session made zero claims or loads for that retained B.
The native operation is mov DWORD PTR [rsp+0x4],r12d; B48955 is a full-width
zero store to compiler-private fp-424 before the native stack dispatch.
xframe174 was saved and dropped at
/workspaces/kprog-raw/worktrees-saved/kprog-xframe174-20261207T052727Z/.
Its compiler observations and command records were preserved before scratch cleanup.

Candidate 6f264f092077494710b2de08d44aaf8aae188158 Split zero-extended private spills into exact low and high words (unlanded).
The candidate recovers e938147f93 and adds a 66-line lowering/proof change.
The xframe170 diagnostic of 632b88c3a4 has fp-328 with 2,774 forms at leading
head B49057 (retained rotating suffix), fp-424 with 2,773 and R0 with 2,081.
The candidate's fp-328 is slot 252; stores B48558 and B48744 follow native
MOV EDX,ESI at P 0x13f2 and P 0x1442. Both qualify for the new lowering.
A full-width private scalar spill with a locally proved zero upper half is
stored as its exact low 32 bits and an immediate zero high word. Every byte,
native value and eight-byte frame cell retains its meaning. Addressed,
partial, volatile, atomic and unknown-upper-half storage keeps its lowering.
The proof recognizes the exact 32-bit tied self-move and COPY definitions;
calls forget caller-saved facts. The standard checker is unmodified.
Design sentence: 受保护的 service 把忠实解释器 I 特化到 P.
Five current freeze evidence rows accompany the recovered production paths.

Checks pass: 10 focused CFG cases; 70 byte-equivalence cases; LLVM MIR parser.
Retained-MIR integration identifies 247 split stores, including slot 252 at
blocks 33659 and 33675. Tests and instruction evidence are in this receipt.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Pipeline PID 1182638 started 2026-12-07T05:27:27.475204+00:00.
Generation uses CPUs 16-19 under a 6 GB virtual-memory limit. The driver
runs guest loads outside that limit, compares with the retained xframe174 B,
and stops on same, retained or busy. A reserved different B gets one load,
durable index add and vlog.py. Only request post-0s9h2j is generated.
Raw output /workspaces/kprog-raw/xframe175/; expected generation finish about
2026-12-07T05:36Z and first load finish about 05:39Z.
Worktree /var/tmp/kprog-worktrees/kprog-xframe175 remains for the pipeline;
TTL ends about 08:20Z. No production change has landed; no candidate verdict
yet exists. The session ends while the job runs, following the no-wait rule.

Exact next step: read generation.exit and load.exit/load.json once.
Do not repeat an indexed comparison, claim or load. On a named gain land
with wt.sh land xframe175 and record the landed source identity. On refusal,
record its first B index, P mapping, processed count and frame next to B48955,
then save/drop xframe175 and use the measured instruction for the next
semantics-preserving lowering change. On generation error finish only that
missing step. Preserve raw evidence and remove compiler scratch after mapping.
Blocker: candidate generation/verdict pending; PID 1182638 owns that step.
