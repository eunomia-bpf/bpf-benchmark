# Arm64 bounded-copy result range propagation

Candidate e873623593 removes the empty assembly result barrier from ARM64_SIM_L_COPY_SCALAR8_INTO, restoring ordinary compiler range propagation for the unchanged packed byte/count result. It includes the predecessor full-width and recovered-load destination convergence. The cumulative production delta is 18 additions and 18 deletions across kprog/arm64/arm64_sim_local_bpf.h and kprog/formal/c/VerifierLoopShaping.h. Design boundary: native branches, flags, memory operations and fault behavior have faithful verifier-checkable eBPF representations.

The executed baseline/candidate load-routing comparison passed 42240 cases covering all four widths, 33 destinations, 16 tags, both fault outcomes and ten payload values, including read, writeback and stack-release effects. The copy helper body, byte order, first-zero stop, returned count and recovery choices are unchanged; the deleted empty assembly emits no runtime operation. git diff --check passed. Focused self-review found no unrelated production edits.

Both named requests generated successfully from e873623593a3441080c3d85f9f48b5f36b505ac0. bsame.py reported different for each against the most recent indexed retained B. Context lookup found no retained verdict for either new B; atomic claims granted exactly two first loads. Both loads completed once on Spark1 and their refusals were durably added to the shared verdict index. Verification-tool source commit: 42fcceacadeccb063f960d8a1beeaca6b036c403. Guest identity and package hashes are attached.

- post-BGQq50: refused at B29212, 16777217 processed instructions, stack depth 424; arm64_l_2198: (source line 23820). processed 16777217 insns (limit 16777216) max_states_per_insn 69 total_states 1613708 peak_states 14161 mark_read 0.

- post-H1lcV9: refused at B12889, 16777217 processed instructions, stack depth 208; arm64_l_27e4: (source line 28066). processed 16777217 insns (limit 16777216) max_states_per_insn 162 total_states 1333628 peak_states 35242 mark_read 0.

These verdicts record the checker instruction-processing limit. No source-semantic defect was established. Each earlier verdict stays with its B and generating commit.

Retained named-cohort counts, before -> after:
- arm64/Tracee: 13/31 -> 13/31
- arm64/Tetragon: 0/2 -> 0/2
- x86/Tracee: 7/8 -> 7/8
- x86/Tetragon: 0/2 -> 0/2
- Total: 20/43 -> 20/43

No acceptance gain occurred, so the production candidate remains unlanded. wt.sh drop saved the committed candidate at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper29-20261204T180017Z and removed the task worktree. Raw B, generation records, contexts, logs and index evidence remain under /workspaces/kprog-raw/copyhelper29.

Next step: follow incoming register tags and offsets through the enclosing native walks at post-BGQq50 0x2198 and post-H1lcV9 0x27e4, and simplify invariant address/tag dispatch while preserving per-read recovery and source byte/count behavior. Start from candidate29.patch, evidence29.json and instruction29-mapping.txt here, round28/post-BGQq50-native.json and round28/post-H1lcV9-native.json, ARM64_SIM_L_LOAD_STEP and ARM64_SIM_L_READ_FAULT_INTO in kprog/arm64/arm64_sim_local_bpf.h, and arm64_counted_region_plan in kprog/verifier_shaping.py. Both rendered programs still contain zero numeric path iterators. Generate only these two requests if they remain refused; retained acceptances stay out of generation.

Generation, transfer, guest verification, collection and indexing completed. No background job remains. Checker state growth is the remaining compiler problem.
