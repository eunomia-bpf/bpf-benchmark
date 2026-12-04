# Continuation

The final candidate had no acceptance gain and was saved rather than landed. All generation and guest loads started in this session completed. No generation or load PID remains running. The inherited raw-file server PID 2844005 remains available.

Next step: carry the native bound/type facts through ARM64_SIM_L_COPY_SCALAR8_INTO so the existing scalar-copy iterator survives compilation for post-tOqwks. Determine which compile-time contract component (length <=4095, scalar source or map destination) is not propagated. The native evidence is P0xb70/P0xb90 (mask), P0xb9c (zero exit), P0xbb0 (subtract one), P0xbb4-P0xbbc (padding), and P0xbc0-P0xbdc (copy loop). The padding recognizer now selects the loop, but the final B is unchanged.

Start from /workspaces/kprog-raw/alimit6/nops-candidate.patch, nops-actual-selection-facts.txt, nops-actual-selection.log, nops2-comparison.json, gen-nops/arm64_qemu_corpus_19700101_000002_713901-post-tOqwks/trusted_arm64.bpf.o, and evidence/base1/post-tOqwks-*. Then read kprog/formal/c/VerifierLoopShaping.h (ARM64_SIM_L_COPY_SCALAR8_INTO) and kprog/verifier_shaping.py (append_bounded_copy and Arm64RangeProvenance). Use wt.sh new for the next task; the inherited alimit5 worktree has been dropped.

post-DdXTqg remains at the exploration limit near P0x2980-P0x298c. Its start files are gen-base/arm64_qemu_corpus_19700101_000002_713901-post-DdXTqg/trusted_arm64.bpf.o and evidence/base1/post-DdXTqg-*. The final NOP candidate produced the same B. The remaining expanded cohort starts from kprog/results/verify-tasks/aptr8/programs.tsv and the alimit7 task prompt.
