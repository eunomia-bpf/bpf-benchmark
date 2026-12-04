# Native recovered-load nullability propagation

Candidate 71d065850fe066b71a790cb4441b6340870556b6 restores round29's result-range and load-routing candidate and removes the address-opacity barrier immediately before the map-value null comparison. That comparison performs no address arithmetic. The address-formation barriers remain. The new production delta against round29 is one deletion; the cumulative candidate has 18 additions and 19 deletions. Design sentence: the once-verified faithful ISA interpreter is specialized to the target native code.

42240 full-width load-routing comparisons passed. A further 62208 fault-routing comparisons passed across both base classes, all 16 tag values, XDP/SKB context choices, six address and environment values, displacement and pre-index combinations, including wraparound and environment-observation counts. The standalone fault30.c records the comparison. git diff --check and focused scope/code-size self-review passed.

Both named requests generated successfully from the candidate. bsame.py found different executable B for both compared with each request's most recent indexed retained B. Lookup found no verdict for either candidate; atomic claims authorized exactly two first loads on Spark1. Both verdicts were added to the shared index. Verification-tool source commit: 42fcceacadeccb063f960d8a1beeaca6b036c403. Guest kernel 7.0.0-rc2+; loader, package and guest identities are attached.

- post-BGQq50: refused at B44380, native arm64_l_2a50:, processed 16777217, stack depth 424. processed 16777217 insns (limit 16777216) max_states_per_insn 71 total_states 1624274 peak_states 13712 mark_read 0
- post-H1lcV9: refused at B11942, native arm64_l_2614:, processed 16777217, stack depth 208. processed 16777217 insns (limit 16777216) max_states_per_insn 162 total_states 1333575 peak_states 35285 mark_read 0

These are instruction-processing-limit verdicts. No source-semantic defect was established. Each earlier verdict stays with its B and generating commit.

Retained named-cohort counts, before -> after:
- arm64/Tracee: 13/31 -> 13/31
- arm64/Tetragon: 0/2 -> 0/2
- x86/Tracee: 7/8 -> 7/8
- x86/Tetragon: 0/2 -> 0/2
- Total: 20/43 -> 20/43

No acceptance gain occurred. The candidate was not landed; wt.sh drop saved it at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper30-20261204T181954Z and removed its worktree. Raw generation artifacts, contexts, full logs and verdict-index evidence remain at /workspaces/kprog-raw/copyhelper30.

Next step: specialize the native non-stack memory dispatch from existing source-layout facts while preserving all remaining runtime provenance cases and per-read recovery. Start from candidate30.patch, incoming30.json, evidence30.json, Arm64RangeProvenance.append_access_range in kprog/verifier_shaping.py, and ARM64_SIM_L_MEM_READ_DISPATCH_INTO / ARM64_SIM_L_MEM_WRITE_AT in kprog/arm64/arm64_sim_local_bpf.h. The source-layout analysis reports alias False and may_payload False for post-BGQq50 x13 at 0x2198, x8 and x15 at 0x2a50; post-H1lcV9 x8 at 0x27e4 and x13 at 0x2614. These facts exclude stack storage; they do not establish a unique remaining provenance tag. Establish that dispatch simplification's semantic correspondence before generation. Generate only these two requests if still refused, compare retained executable B, and claim/load each changed B once.

Generation, transfer, guest loads, collection, indexing and instruction/source-state mapping completed. No background work remains. Checker state growth is the remaining compiler problem.
