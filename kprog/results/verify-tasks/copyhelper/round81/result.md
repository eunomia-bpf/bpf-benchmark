# Copy/fill pointer-lifetime diagnosis, round 81

Restored the seven saved copyhelper79 changes in the copyhelper81 task worktree and committed the CFG metadata correction as 225c923d062e9fffded89eeb79e128cadc31ae17, Preserve reconstructed selection control-flow edges. The restored changes are 7b3ecd3959, cd36d00267, 9832005dae, 27d8c0df02, 7073955f4e, b104fc10d5 and 7edf7bbce3. No production change has landed yet.

The retained B at ea69159e6a remains refused for both post-fg2gAp and post-vGBOlO: processed=212719, first refusal B126020, frame=504 B. No new request verdict has been recorded in this session.

B126020 implements source offset 0x800, a 32-bit store through RBX. The entry body copies the result of bpf_map_lookup_elem at 0x3a into RBX at 0x4d, after the null branch at 0x44; RBX has no intervening entry-body definition before 0x800. B133 saves this map-value pointer at stack offset -336, and B126019 reloads that slot into R9. On the recorded path, B128692 zeroes the same slot, B128694 passes its address to the 8-byte helper output at B128696, and B126019 subsequently reads a scalar.

The saved MIR identifies pointer spill315 and helper-output spills678-681 mapped onto it. reconstruct_scalar_selection removed the original prefix successors and emitted new branch/continuation blocks without successors. Twelve blocks therefore lacked explicit branch edges in the graph used by subsequent frame-lifetime analysis. Adding those existing instruction edges restores a 50-block path from helper-output block21530 to pointer-use block6416. Without those edges the lifetime analysis cannot see that path. This is a lowering metadata defect; the source pointer type does not require a runtime change.

The correction records both prefix edges, all new branch edges and the continuation's original successors. The focused comparison reconstructs one selection with two saved loads: executable instruction text is identical before and after this metadata correction, and missing successor blocks decrease from 12 to 0. The corrected full shaping diagnostic has zero missing branch edges, removes the four helper-to-pointer mappings, passes LLVM's machine check, and keeps the frame at 504 B. The pre-correction saved-MIR object compares same with the retained request B, executable identity bc6e02dc5a3cef0774c593d9902925cd12f2e1a92497f1495a4e170fd4f134a6. The corrected diagnostic object compares different. These diagnostic objects received no loads.

Full generation uses this worktree's kprog/verify/gen.py. Its first attempt completed in 402.2 seconds while the source advanced from 7edf7bbce3 to 225c923d06; the generator preserved that attempt and began its normal source-identity retry. The completion driver requires clean, matching start/end identities at 225c923d06 before loading. It then generates the second request with one process under 6 GB, runs bsame against round79, and applies vindex claim/add. Same, retained and busy decisions skip loads. Guest loads run outside the generation memory limit. Verification source is 225c923d06.

Inherited accepted/total counts before -> after, without a new census:

| Application/cohort | Before | After |
| --- | --- | --- |
| copy/fill | 33/43 | 33/43 |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| arm64 Tracee | 26/31 | 26/31 |
| arm64 Tetragon | 0/2 | 0/2 |

Running at handoff: generation pipeline PID235586, generation driver PID235588, intermediate-capture PID235587, completion pipeline PID248013. Expected completion around 2026-12-05T21:34Z. Outputs: /workspaces/kprog-raw/copyhelper81/generation.log, generation1.log, complete.log, gen-x86/<run>-<request>/gen.json, diagnostic-generation.bsame.txt, load-decisions-<request>.json and loads-<request>.results.json. The completion pipeline records its second-generation PID in complete.log. The worktree /var/tmp/kprog-worktrees/kprog-copyhelper81 was created at approximately 21:06Z and must be landed or saved/dropped before 2026-12-06T00:06Z.

Exact next step: read complete.log and both generation identities; summarize any actual load with coordinator/tools/vlog.py, retain each indexed verdict, and update this receipt. If the named requests gain, run wt.sh land copyhelper81 and record the landed hash. Otherwise run wt.sh drop copyhelper81 and retain the saved candidate path with the new instruction evidence. Remove /var/tmp/kprog-tmp/copyhelper81 after its jobs finish. No paper or performance work was performed. Blocker to landing: the full-generation comparison and indexed request verdicts are still running.
