# Native nonstack metadata and recovery dispatch

Candidate 786d60a3a325bdac55f960083e2f985d89d81447 restores candidate31.patch and carries the existing source-layout must-nonstack fact through metadata, ghost-payload and recovered-fault dispatch. Nonstack provenance and environment observations retain their original routes. Design sentence: a once-verified, faithful ISA interpreter is specialized to the target native code.

The cumulative candidate changes three production files with 47 additions and 25 deletions. This session adds three dispatch-expression replacements to the predecessor candidate. Focused scope and code-size self-review, Python compilation and git diff --check passed. Observable before/after comparisons passed: 25056 metadata/payload/fault cases, 69264 byte-access dispatch cases, and 42240 full-width load-routing cases. These host comparisons exercise the named routing behavior; they establish no new whole-interpreter proof.

Only post-BGQq50 and post-H1lcV9 still lacked retained acceptance and were generated. Both executable B differed from their most recent retained B according to bsame.py. Index lookups found no retained verdict; two atomic claims permitted two first loads on Spark1, and both verdicts were durably indexed. No request was reloaded. Source commit: 786d60a3a325bdac55f960083e2f985d89d81447. Verification-tool commit: 42fcceacadeccb063f960d8a1beeaca6b036c403. Guest, loader and package identities are attached.

- post-BGQq50: refused at B15450, arm64_l_24fc:, processed 16777217, stack depth 416.
- post-H1lcV9: refused at B14150, arm64_l_22d8:, processed 16777217, stack depth 208.

These are processing-limit refusals. No source-semantic defect was established. Every earlier verdict remains attached to its B and generating commit.

At post-BGQq50 native 0x2550, the recorded source-layout maxima remain UINT32_MAX for w23 and 4095 for w13. Their independent unsigned intervals permit wraparound; a smaller result bound requires a relational proof. This session preserves the source subtraction, flags and wraparound semantics.

Retained named-cohort counts, before -> after:
- arm64/Tracee: 13/31 -> 13/31
- arm64/Tetragon: 0/2 -> 0/2
- x86/Tracee: 7/8 -> 7/8
- x86/Tetragon: 0/2 -> 0/2
- Total: 20/43 -> 20/43

No acceptance gain occurred, so production was not landed. wt.sh drop saved the production commit at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper32-20261204T185330Z and removed the worktree. Raw artifacts and logs remain at /workspaces/kprog-raw/copyhelper32.

Next step: restore candidate32.patch in a new task worktree. Inspect the equality-branch provenance at post-H1lcV9 native 0x22d4/0x22d8 (x9 versus x11, branch to 0x11ac), and post-BGQq50 native 0x24f8/0x24fc (x25 versus x8) plus 0x2500 (x25 versus x12). Start from instruction32-mapping.txt, evidence32.json, incoming32.json, ARM64_SIM_A64_CMP_BRANCH in kprog/arm64/arm64_sim_local_bpf.h, and Arm64RangeProvenance.append_compare_range in kprog/verifier_shaping.py. Preserve pointer identity, native comparisons and environment observations while carrying any source-proven relational facts. Generate only these two requests if still refused, compare retained B, and claim/load each changed B once.

Generation, guest loads, collection and verdict indexing completed; no task background jobs remain. Checker state growth remains unresolved. Container disk free space measured 97 GiB after the run; this task's compiler intermediates were removed. Restore the COMMON.md free-space floor before starting further generation.
