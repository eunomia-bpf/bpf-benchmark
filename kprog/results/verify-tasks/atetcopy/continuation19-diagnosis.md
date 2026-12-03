# Current-master copy-offset candidate

Current master 2c9d2c9dc3 plus candidate12 generated post-3zovZd once and loaded it once in the separate Spark1 2-vCPU, 2-GiB KVM guest. The guest powered down after load.status=0. The source-start/end hashes match. Verification-tool commit c6db3ef927932077af2c9cbe7b9507c483d222f9.

The checker refuses B4142: R1 bitwise operator ^= on pointer prohibited; processed 17,209 instructions, stack 392. B4135 masks the offset to 0..16383. B4136 loads a map-value pointer at fixed offset 144; B4137 adds that scalar. B4141 copies the pointer to R1, B4142 complements it, B4143 shifts it right 63, and B4144 branches on the result. B4146 separately compares the pointer against signed zero.

Native P0xb08 masks x8 to 16383; P0xb0c adds the native base; P0xb10 adds 144 and updates NZCV. P0xb14 preserves flags. P0xb18 tests PL, and P0xb1c tests bit 63 of x2. Reconstructed source lines 2308/2311/2314/2317 identify these operations. The generated B debug attribution groups B4139-B4143 at line 2311; the instruction and register evidence identify the sign calculation consumed by line 2314. Reconstruction only renders C from retained P with the same generator; it generates and loads no second B. The section kprobe/trusted is the service's normalized section for prog_type 2.

ARM64_OP_ADDS_IMM dispatches through KPROG_ARM64_EXEC_ARITH_WRITEBACK to KPROG_ARM64_SET_ADD_FLAGS. Its N expression tests the result sign bit; KPROG_ARM64_EVAL_COND_DECL implements PL as !N. This is the source path whose sign-bit computation becomes pointer XOR. The checked scalar copy offset remains bounded at this refusal. The checker retains its ordinary pointer rules.

Named Tetragon baseline: 0 accepted / 16 refused. This step: 0 accepted / 1 refused / 15 not loaded. The preceding candidate12 run retains its separate 16 accepted / 0 refused result. No P-side classification is assigned. Production changes landed: 0; test lines added: 0. Application-wide and all-program master totals come from the coordinator census.

Next: start from candidate.patch, generated-source-context.txt, interpreter-context.txt, native-context.txt and refusal-disassembly.txt. Investigate a faithful typed-pointer representation of native P0xb10 N and P0xb18 PL, preserving P0xb1c bit 63, before generating another candidate. Preserve all pointer bits and branch semantics; a real stock-rule refusal remains recorded. After post-3zovZd accepts, generate/load the other 15 requests once each and land only the cohort gain.
