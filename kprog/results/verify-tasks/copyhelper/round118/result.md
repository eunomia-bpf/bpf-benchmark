Copy/fill qword iterator addressing, round 118

Predecessor f97b17cc0a generated post-fg2gAp successfully in 172.3 seconds. Its object frame is 512 bytes rather than the required prior 504 bytes; load.py stopped before comparison, claim or guest load. post-vGBOlO was not generated. pipeline.exit and load-0.exit are 1. There was no new checker verdict to summarize. The later read-only bsame comparison against retained round115 B is different. predecessor-evidence.json preserves the object/source identity, 208 references to offset -512, their BTF source mappings, and the initial instruction sequence. The references span multiple native source sites; this receipt makes no claim that a particular spill alone caused the frame growth.

Production f52012c134 — Use the iterator-written index for ordered map qword addresses. Eleven additions and three deletions, including two freeze-record lines, pass the exact zero-extended P0x1340 iterator offset into the shared P0x1342/P0x1346 map-memory arm. Recognition already requires the memory bases and loaded register to be disjoint from the index and counter. The decoded index write, ordered qword load/register-write/store, other-domain fault recovery and stack metadata remain intact. Design sentence: “用一个目标 ISA 的忠实解释器 I(不插任何检查的纯翻译器)”. Frame reduction remains to be measured.

Test b6f9af07c0 — Check iterator addressing against ordered qword cell reads. Nine additions and six deletions extend the emitted-code comparison to both the modeled-register index and directly supplied iterator offset. All 4,864 overlapping-address/domain cases and two locked-operation fallback cases passed (unit.log). An initial test invocation supplied a native object where the test expects a proof-object directory; the corrected invocation passed before committing.

Both commits remain in /var/tmp/kprog-worktrees/kprog-copyhelper117 on top of f97b17cc0a and the predecessor candidate chain. Nothing from this round has landed. Generation source is clean b6f9af07c0; source-identities.json records matching candidate/shared launcher and map-shape contents at launch.

Active detached pipeline PID 627030 started 2026-12-06T06:38:16Z; generation driver 627032 was active at 06:39:03Z. Expected completion approximately 2026-12-06T06:46Z. It generates only post-fg2gAp and post-vGBOlO, serially, on CPUs12-15 with a separate 6 GB limit for each generation. The loader records each frame and requires 504 bytes before bsame comparison against retained round115 B. Same retains its verdict without a load; different uses the shared index, with reserved permitting one load and retained/busy stopping. Guest loads use CPUs8-11 outside the generation memory limit. No diagnostic reload was started.

Outputs: /workspaces/kprog-raw/copyhelper118/gen/, loads/, generation-0/1.log and .exit, load-0/1.log and .exit, pipeline.log, pipeline.exit. Scripts: pipeline.sh and load.py. Compiler products: /var/tmp/kprog-tmp/copyhelper118/. Raw output, B and evidence remain on /workspaces.

Retained counts before -> after (no census refresh):
- Named x86 Tetragon: 0/2 -> 0/2.
- Copy/fill cohort: 33/43 -> 33/43.
- x86 Tracee: 7/8 -> 7/8.
- arm64 Tracee: 26/31 -> 26/31.
- Named arm64 Tetragon: 0/2 -> 0/2.

Exact next step: after PID 627030 exits, read pipeline.exit, generation/load exits, frame files, comparisons and index decisions. Do not regenerate a completed request or repeat a claim/load. Summarize each actual load with coordinator/tools/vlog.py. If a named request gains, land the full committed chain with bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land copyhelper117 and record the landed source and verdicts. If the 504-byte frame assertion stops the pipeline, retain its measured frame and instruction evidence before choosing the next lowering change. If both requests remain refused, map the first refusal to P and record the next measured instruction; save/drop the candidate with wt.sh drop copyhelper117 when ending without further candidate work. Preserve every earlier verdict with its B. Remove finished compiler scratch only after its consumer ends. The worktree expires at 2026-12-06T09:25Z; land or save/drop before 08:55Z where possible.

Blocker: the committed candidate generation and first-verdict pipeline is active. The session ends under the no-waiting rule with no new candidate verdict. Keep the worktree unchanged while the pipeline runs.
