# Tracee local-copy stack-tag lowering

The retained capture at source 14517c03f7 has 693,783 visits across 18,049 instructions. B27818-B27824 each have 1,327 visits. Their sampled offsets are 0 through 30 in steps of two, and B27821 derives word indices 9 through 12. BTF identifies the store macro at generated line 45066; the native proof identifies P0x3a58, strb w8, [x10, w9, uxtw], into the local buffer at SP+0x48. The full state differences are retained in instruction-evidence.json.

The candidate retains the saved copy-helper implementation and makes the packed stack-tag setter an ordinary local-memory update. Its address, masks, shift, source tag byte and resulting tag bytes are identical. LLVM may then simplify redundant metadata updates. The instruction-checking algorithm, source program, local byte-copy contents and native memory outcomes are unchanged.

Named application: Tracee. Before: 0 accepted / 3 requests. Candidate generation and first changed-object verdicts are pending. Raw products: /workspaces/kprog-raw/agenerr39/. The prior capture mapping failed only because its temporary generated C file had been removed; mapping was recovered from the retained object and native proof.

Design sentence: specialize the faithful interpreter to P and pass its B to the stock checker (kprog/docs/design.md, row 3).
