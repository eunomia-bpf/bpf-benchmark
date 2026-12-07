xframe178 recorded the xframe177 verdict and implemented reaching-lifetime displacement spills.

Retained B at 2677a0389b600f27cf025b4be98d753a0b595612 differs from
xframe176. Its one indexed load refused at B49000, P 0x1490, after
16,777,217 processed instructions; frame and rounded call chain are 448 B.
The preceding B at 4b9ee7cc88 refused at B61084, P 0x2d8, after 74,621
processed instructions. These verdicts stay with their B and source commits.
vlog.py summarized the retained log; this session made zero repeated claims
or loads. B49000 is a full-width zero store to compiler-private fp-424 at
the native stack-store dispatch. The exact BTF source record maps to the
SP comparison immediately after native mov DWORD PTR [rsp+0x4],r12d.
The log reports max_states_per_insn 22, total_states 815274 and peak_states
1293012. instruction-evidence.json and first-refusal.txt preserve the mapping.

Candidate 40253dc30837ee200dee43b745f01025e3b784ac (unlanded):
Preserve displacement metadata per reaching spill lifetime.
It recovers the xframe177 lowering while keeping current master tag and
frame-web additions. A CFG predecessor walk retains whole scalar stores
only when they reach a full-width reload consumed by no-wrap displacement
arithmetic. Other lifetimes of the same private cell use exact low and
zero-high word stores. Native values, initialized bytes and frame allocation
retain their meanings. The stock checker remains unchanged.
Design sentence: 受保护的 service 把忠实解释器 I 特化到 P.
Five current freeze evidence rows accompany the recovered production paths.

Checks pass: 16 CFG cases, 70 byte/value equivalence cases, eight displacement
cases, six reaching-lifetime cases, Python parsing and LLVM MIR parser.
Retained-MIR integration gives 149 split stores and 54 narrowed reloads;
slot 255 contributes 104 split stores and 52 narrowed reloads while retaining
its displacement-reaching definitions and reloads. The consumed parser
product was removed. The xframe177 worktree was saved and dropped at
/workspaces/kprog-raw/worktrees-saved/kprog-xframe177-20261207T061831Z/.
Its 13 scratch log/JSON records were archived before consumed compiler
intermediates were removed; retained B, logs and verdicts remain on /workspaces.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Pipeline PID 1234143 started 2026-12-07T06:18:31Z.
It generates only request post-0s9h2j with this worktree's gen.py on CPUs
16-19 under a 6 GB generation limit. Guest loads run outside that limit.
It compares against xframe177 with bsame.py and stops on same, retained or
busy. A reserved different B receives one load, durable index add and vlog.py.
Verification source: 42fcceacadeccb063f960d8a1beeaca6b036c403.
Raw output: /workspaces/kprog-raw/xframe178/.
Expected generation finish about 06:28Z; first load finish about 06:30Z.
Worktree: /var/tmp/kprog-worktrees/kprog-xframe178; TTL ends about 09:15Z.
No production change has landed; candidate verdict and layout are pending.
The session ends while the job runs, following the no-wait rule.

Exact next step: read generation.exit and load.exit/load.json once.
Do not repeat a completed comparison, indexed claim or load. If the named
request gains, land with wt.sh land xframe178 and record landed identity.
On refusal record first B index, P mapping, processed count and frame next
to B49000 / 16,777,217, then save/drop xframe178 and change the measured
value with native semantics preserved. On generation error finish only the
missing step. Preserve raw records and remove compiler scratch after mapping.
Blocker: candidate generation/verdict pending; PID 1234143 owns that step.
