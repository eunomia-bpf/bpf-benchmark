Copy/fill qword dispatch, round 117

Candidate production 5a2fd1d124 shares the map-value domain of the ordered 64-bit load/store at P0x1342/P0x1346 inside the recognized qword iterator. The retained round116 B was refused at B43637 after 16,777,217 processed instructions; instruction-context.json maps it to that pair. This round makes no state-histogram claim: the retained instruction evidence identifies the dispatch site, and source inspection identifies the separate memory-domain selections in its load and store.

The new map-value/map-value branch performs the same qword load, complete destination-register write and qword store, in order. All other domains use the original decoded operations, including scalar fault recovery and stack metadata. Locked operations also retain those operations. The iterator, iteration count, exit reconstruction, source program and checker are unchanged. Design sentence: “用一个目标 ISA 的忠实解释器 I(不插任何检查的纯翻译器)”. Production: 27 additions and two deletions, including two freeze-record lines.

Test f97b17cc0a checks 2,432 emitted-code cases across overlapping addresses and all four map-value/domain combinations, plus two locked-operation fallback cases; all passed. The restored predecessor chain ends at 12ba56081d, corresponding to saved ffc1b6627c. Candidate generation source is f97b17cc0a920e10a80792ce6b0e9e082babf862. source-identities.json records identical guest-launcher, guest-verifier and map-shape file contents in the candidate and shared tree at launch.

Active pipeline PID 614847 started about 2026-12-06T06:28Z. Its first generation is active (Python 614849/614881, clang 614913 observed 06:29Z). Expected completion approximately 2026-12-06T06:45Z. It generates only post-fg2gAp and post-vGBOlO, serially, on CPUs12-15, with the 6 GB limit applied separately to each generation. Each generated B must retain the 504-byte object frame before comparison with round116 through bsame.py. Same B keeps its verdict without a load; changed B uses the shared index, with reserved permitting its first load, retained/busy stopping. Fresh guest loads use CPUs8-11 outside the generation memory limit. No ordinary diagnostic reload was started.

Outputs: /workspaces/kprog-raw/copyhelper117/gen/, loads/, generation-0/1.log and .exit, load-0/1.log and .exit, pipeline.log, pipeline.exit. The driver and loader are pipeline.sh and load.py there. Compiler scratch: /var/tmp/kprog-tmp/copyhelper117/. At receipt time no new candidate verdict exists; no change has landed.

Retained counts before -> after (no census refresh):
- Named x86 Tetragon: 0/2 -> 0/2.
- Copy/fill cohort: 33/43 -> 33/43.
- x86 Tracee: 7/8 -> 7/8.
- arm64 Tracee: 26/31 -> 26/31.
- Named arm64 Tetragon: 0/2 -> 0/2.

Exact next step: read pipeline.exit and the generation/load decisions. If the first generation or load has failed, correct only the named failed step and continue without regenerating or reloading any retained B. Summarize each actual load with coordinator/tools/vlog.py; keep its indexed verdict with the candidate and B. If either named request gains, land copyhelper117 through wt.sh land, then commit the final receipt. Otherwise record the candidate refusals and nearest instruction evidence, save/drop copyhelper117 through wt.sh drop, and commit the final receipt. Remove only this task's compiler scratch after its consumer ends. Preserve all B, logs and receipts. The worktree was created at 06:25Z; finish landing or saving/dropping before 09:25Z, preferably before 08:55Z.

Blocker: candidate generation and first-verdict pipeline are still running. This session ends under the no-waiting rule with the source committed and the continuation specified.
