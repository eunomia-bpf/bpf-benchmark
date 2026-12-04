# Native must-nonstack access dispatch

Candidate e47c968605 restores candidate30.patch and uses the existing native source-layout must fact (alias False and may_payload False) to specialize simple GPR-base memory instructions without writeback. Candidate 53f5ad78462dcc2680097f312df6b56a3981b55f applies that fact to read-source dispatch as well as write dispatch. Every remaining provenance source and recovered-read route retains its existing behavior. Design sentence: a once-verified, faithful ISA interpreter is specialized to the target native code.

The cumulative candidate changes three production files, with 44 additions and 22 deletions; 18 additions and 19 deletions come from round30. The new step contributes 26 additions and 3 deletions. A focused scope and code-size self-review, Python compilation and git diff --check passed. Extracted before/after dispatch macros passed 69264 observable routing comparisons, including the unspecialized base and stack cases. The existing full-width load comparison passed 42240 cases covering widths, destinations, tags, faults, payloads, reads, writeback and release effects. These host comparisons exercise routing; they do not establish a new whole-interpreter proof.

Only the two named requests still lacking an acceptance were generated. Final generation used source commit 53f5ad78462dcc2680097f312df6b56a3981b55f. An initial generation was stopped while the read-dispatch candidate was completed; it produced no load. Both final executable B differed from each request's most recent retained B according to bsame.py. Index lookup found no retained verdict, atomic claims permitted two first loads on Spark1, and both verdicts were durably indexed. No request was reloaded. Verification-tool source commit: 42fcceacadeccb063f960d8a1beeaca6b036c403. Guest kernel 7.0.0-rc2+; loader, package and guest identities are attached.

- post-BGQq50: refused at B28041, arm64_l_2550:, processed 16777217, stack depth 424.
- post-H1lcV9: refused at B12032, arm64_l_2700:, processed 16777217, stack depth 208.

These are processing-limit refusals. No source-semantic defect was established. Every earlier verdict remains attached to its B and generating commit.

Retained named-cohort counts, before -> after:
- arm64/Tracee: 13/31 -> 13/31
- arm64/Tetragon: 0/2 -> 0/2
- x86/Tracee: 7/8 -> 7/8
- x86/Tetragon: 0/2 -> 0/2
- Total: 20/43 -> 20/43

There was no acceptance gain, so the candidate was not landed. wt.sh drop saved both production commits and removed the task worktree at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper31-20261204T184013Z. Raw artifacts and full logs remain at /workspaces/kprog-raw/copyhelper31.

Next step: restore candidate31.patch in the next task worktree. Follow the same proven nonstack fact through the associated metadata and recovered-fault dispatch at post-H1lcV9 native 0x2700 (ldr x8, [x8]), starting with ARM64_SIM_L_MEM_READ_TAG_INTO, ARM64_SIM_L_MEM_PAYLOAD_INTO and ARM64_SIM_L_READ_FAULT_CALL_INTO in kprog/arm64/arm64_sim_local_bpf.h and Arm64RangeProvenance.append_access_range in kprog/verifier_shaping.py. The refusing path reads kprog_unspec and branches on its value; preserve all remaining environment observations and provenance cases. For post-BGQq50, inspect native 0x2550 (subs w8, w23, w13): incoming31.json records maxima 4294967295 and 4095 respectively. Keep the source subtraction, its flags and wraparound semantics when carrying its range. The current evidence does not establish that either proposed extension will yield acceptance. Generate only these two requests if still refused, compare retained B, and claim/load each changed B once.

Generation, guest loads, collection and verdict indexing completed. No background job or operational blocker remains. Checker state growth is the remaining compiler problem.
