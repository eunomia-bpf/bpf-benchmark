# xframe134 result

Production candidate a307b24f61 — Specialize proved epilogue transfers and frame retirement together.
Restores the unlanded chain through 59c0f1c9bb on master base a2384a89bf.
Production +1995/-67, tests +2948/-0, freeze evidence +19/-0. Candidate has not landed.

Exact retained-object attribution is recovered without regeneration or reload.
B435117: DWARF line 5413, column 14003 -> BTF line 5421 -> P0x157b POP RBX.
B435174: DWARF line 5413, column 3248 -> BTF line 5415 -> P0x157b POP RBX.
B435178: DWARF line 5415, column 14003 -> BTF line 5423 -> P0x157c POP R12.
Each DWARF source line equals the BTF invocation text in the reconstructed C.
Columns above 1023 overlap the packed BTF line field: ((DWARF_line << 10) | column) >> 10 exactly reproduces all three recorded BTF lines. The numeric discrepancy comes from this packing, rather than different native operations.
The retained object's SHA256 is 74160a541c69ac4876a0cc35075fd17dfe9bbe30fc0cccd716a782f36b796e79.

The complete mapping recovers 20,685 exact DWARF source records. Its recorded visits are:
P0x1577–P0x1585 epilogue 8,820,150; P0x8d1/P0x8d5/P0x8d6 epilogue 2,130,514;
outlined retirement helper 2,523,441; other 3,303,112; total 16,777,217.
The joint epilogue/retirement groups total 13,474,105 visits.
The prior B at 59c0f1c9bb remains refused: first refusal B434968 / P0x1553,
processed 16,777,217, frames 488+0 bytes, rounded chain 512 bytes, 447,698 slots.
The retained ordinary log was summarized with vlog.py; its output is retained.

The candidate specializes the whole proved monotone epilogue for each incoming
aligned native SP origin, including -184/-168 at P0x1577 and -120 at P0x8d1.
Each origin assignment is identical to the statically proved native value.
The original ADD flags, POP reads/transfers, pointer-tag retirement, saved-return
read and return-target facts stay at their native operations. Exact released
word stores follow the last allocated read, replacing the retirement loop.
Unaligned cases keep the existing lowering. No native application source changed.
Follows kprog/docs/design.md: 忠实解释器 I 与目标 ISA 真实语义的等价 (I 不插任何检查、逐条忠实翻译).
The 217-test recovered suite passes in 3.384 seconds. The production-macro host
comparison checks both aligned origins, register values/tags, saved return,
released bytes and untouched bytes under undefined-behavior instrumentation.
The focused group and host suites pass 5 and 3 cases; git diff --check passes.

Counts before -> after (supplied application counts; no new census):
Tetragon named 0/33 -> 0/33, application 68/116 -> 68/116;
Tracee named 0/19 -> 0/19, application 132/165 -> 132/165.

Pipeline PID 193925 started 2026-12-06T18:40:22Z; generator child PID 193929.
It generates post-0s9h2j from a307b24f61 with worktree gen.py on CPUs 16–19,
under 6 GB. Expected generation finish about 18:51Z, checker finish about 18:52Z.
Outputs: /workspaces/kprog-raw/xframe134/{generation.exit,pipeline.finished,load.json,candidate-layout.json}.
The driver compares against retained 59c0f1c9bb B with bsame.py, checks fewer than
1,048,576 slots and rounded chain at most 512 bytes, and stops on same B.
It then claims through vindex: exit 0 retained and 3 busy stop; exit 1 reserved
permits one load. Guest uses CPUs 12–15 and 16G outside the generation limit.
A first checker verdict is added to vindex; generation and load logs stay on PVC.
The worktree /var/tmp/kprog-worktrees/kprog-xframe134 stays available to this
pipeline and continuation; it was created about 18:29Z. Land or save/drop by 21:00Z.
The completed reconstruction intermediate has been removed; running generation
intermediates remain at /var/tmp/kprog-tmp/xframe134 until that step completes.

Exact next step: once pipeline.finished exists, inspect generation.exit, load.exit,
load.json and candidate-layout.json. Summarize a completed checker log with vlog.py.
Finish only missing comparison/claim/add operations, with zero repeated loads.
If post-0s9h2j gains, confirm the dated freeze evidence and run wt.sh land xframe134;
then generate only the other named requests still refused from the recovered list.
If refused, map its first refusal through DWARF and BTF, record instruction,
processed count and frames, and save/drop xframe134. If generation/layout fails,
record the precise failure and adjust only its measured cause before a new B.
No external blocker is identified. Candidate generation, comparison and verdict
are pending; this session ends because the remaining work depends on the running pipeline.
