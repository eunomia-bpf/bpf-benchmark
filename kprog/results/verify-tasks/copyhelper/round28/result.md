# Arm64 recovered-load destination convergence

The continued copyhelper27 worktree contained candidates 9fe22c9329e918269c885258c2f0eb21212a4508 (share full-width scalar/tagged destination writes) and 382d1bc911e2ffedb7c270369841154dc22d45ec (describe the exact eight-byte inline-assembly input). Candidate 48c8b3baab shares the recovered-fault and normal destination write while preserving zero recovery, tags, payloads, stack release, and the normal-only memory pre/post effects. The cumulative production delta is 18 additions and 17 deletions in kprog/arm64/arm64_sim_local_bpf.h. Design sentence: a once-verified, faithful ISA interpreter specialized to the target program preserves native memory accesses and control flow.

The executable baseline/candidate comparison passed 42240 cases covering all four widths, 33 destinations, 16 tags, both fault outcomes and ten payload values. Four inline-assembly input cases produced identical instruction sequences for positive, negative and dynamic offsets and aliased read/store ordering. The cumulative patch passed git diff --check.

The first candidate's two changed B were each loaded once and indexed in the predecessor session. Both reached 16777217 processed instructions. The second candidate generated two equivalent B: bsame.py reported same for each, and the index reused both retained refusals with zero loads. In this session, candidate 48c8b3baab generated two different B, passed context lookup and atomic first-load claims, and each received one load on Spark1. Both refusals were durably added to the shared verdict index. The verification-tool source commit is 42fcceacadeccb063f960d8a1beeaca6b036c403; guest identities and package file hashes are attached.

- post-BGQq50: refused at B35313, 16777217 processed instructions, stack depth 424; source line 26267 maps to native 0x2534, ldr x12,[x8]. Its log reports max_states_per_insn 97, total_states 1459653 and peak_states 17103.
- post-H1lcV9: refused at B9299, 16777217 processed instructions, stack depth 200; source line 22377 maps to native 0x1fa8, and w13,w8,#4095. Its log reports max_states_per_insn 157, total_states 1377918 and peak_states 34897.

These are recorded checker instruction-processing-limit refusals. No source-semantic defect was established. Earlier verdicts remain associated with their own B and generating commits.

Retained named-cohort counts, before -> after:
- arm64/Tracee: 13/31 -> 13/31
- arm64/Tetragon: 0/2 -> 0/2
- x86/Tracee: 7/8 -> 7/8
- x86/Tetragon: 0/2 -> 0/2
- Total: 20/43 -> 20/43

No candidate gained acceptance, so production was saved unlanded with wt.sh drop copyhelper27. The saved worktree commits and patch are at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper27-20261204T174325Z. Raw outputs remain at /workspaces/kprog-raw/copyhelper27, including generated28, candidate28-comparisons.json, contexts28 and verdicts28. The task worktree was removed.

Next step: reduce repeated tag/offset state in the enclosing native loops around 0x2534 and 0x1fa8. Start from candidate28.patch, evidence28.json, instruction28-mapping.txt, post-BGQq50-native.json and post-H1lcV9-native.json in this receipt. Relevant production code is ARM64_SIM_L_LOAD_STEP and its memory/tag operations in kprog/arm64/arm64_sim_local_bpf.h, and arm64_counted_region_plan in kprog/verifier_shaping.py. The rendered source has zero numeric path iterators for both requests. Generate only these two still-refused requests; the earlier acceptances keep their retained verdicts.

Generation, transfer, guest verification, collection and indexing finished. No background job or infrastructure blocker remains; checker state growth is the remaining compiler problem.
