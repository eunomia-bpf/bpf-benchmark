xframe177 recorded the xframe176 refusal and implemented whole scalar displacement spills.

Retained B generated at 4b9ee7cc88696987bd7ad1ba846ef7a135f0c22f differs
from xframe175. Its one indexed load refused at B61084, P 0x2d8, after
74,621 processed instructions; frame and rounded call chain are 448 B.
The preceding B at 6f264f0920 refused at B61083, P 0x2d8, after 74,539
processed instructions with a 448 B frame. The earlier verdicts remain.
This session ran vlog.py and made zero repeated claims or loads.
At B61057 the word reload of fp-352 retains 0..0xffffffff; B61058 adds
144, and B61084 reads u64 through that offset into a 25,632-byte map value.
The exact BTF source record maps it to native ANDN at P 0x2d8, source
line 646. instruction-evidence.json and first-refusal.txt retain the evidence.

Candidate 2677a0389b600f27cf025b4be98d753a0b595612 (unlanded):
Keep displacement operand intervals in whole scalar spills.
It recovers 4b9ee7cc88 and adds 17 lowering lines. A private eight-byte
cell whose reload feeds an immediate no-wrap displacement addition keeps
whole scalar stores and reloads, retaining scalar interval metadata.
The native bytes, initialized bytes and frame allocation keep their meanings.
Design sentence: 受保护的 service 把忠实解释器 I 特化到 P.
Five current freeze evidence rows accompany the recovered production paths.

Checks pass: 16 CFG cases, 70 byte/value equivalence cases, eight focused
address-spill cases, and LLVM MIR parser. The retained MIR preserves all
484 accesses to slot 255; 76 other proved-u32 stores split and four reloads
narrow. The consumed parser product was removed.
The xframe176 worktree was saved and dropped at
/workspaces/kprog-raw/worktrees-saved/kprog-xframe176-20261207T060117Z/.
Its 15 scratch log/JSON records were archived before removing its consumed
compiler intermediates; retained B, run logs and verdicts remain on /workspaces.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Pipeline PID 1217389 started 2026-12-07T06:01:17Z.
It generates only request post-0s9h2j with this task worktree's gen.py,
on CPUs 16-19 under a 6 GB generation limit. Guest loads run outside
that limit. It compares against xframe176 with bsame.py, then stops on
same, retained or busy. A reserved different B receives one load, index
add and vlog.py. Verification source: 42fcceacadeccb063f960d8a1beeaca6b036c403.
Raw output: /workspaces/kprog-raw/xframe177/.
Expected generation finish about 06:10Z; first load finish about 06:11Z.
Worktree: /var/tmp/kprog-worktrees/kprog-xframe177; TTL ends about 09:00Z.
No production change has landed; candidate verdict and layout are pending.
The session ends while the job runs, following the no-wait rule.

Exact next step: read generation.exit and load.exit/load.json once.
Do not repeat a completed comparison, indexed claim or load. If the named
request gains, land with wt.sh land xframe177 and record landed identity.
On refusal record first B index, P mapping, processed count and frame next
to B61084 / 74,621, then save/drop xframe177 and change the measured value
with native semantics preserved. On generation error finish only the missing
step. Preserve raw records and remove compiler scratch after mapping.
Blocker: candidate generation/verdict pending; PID 1217389 owns that step.
