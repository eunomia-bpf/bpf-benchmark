REP register-cell representation evidence

Parent source: 41d764e840. All lines below refer to that source.

VerifierLoopShaping.h x86 consumers:
- Lines 144-150: scalar-copy source requires scalar tag, destination requires map-value tag. READ_REG_PTR materializes destination; READ_REG supplies native numeric source bits. Stack tags do not enter this branch.
- Lines 164-167: STOS reads RCX/RAX as native numeric bits; RDI through READ_REG_PTR supplies a materialized arena address.
- Lines 198-202: MOVS reads numeric RCX and materialized RSI/RDI. Tagged loads/stores at 180-191 receive materialized addresses, preserving memory behavior.
- Lines 227-238: CALL_MEM reads materialized RSI/RDI and numeric RSI/RDX. Lines 248-254 pass materialized addresses to tagged accesses. Its RAX return at 256-257 is a separate writeback consumer, unchanged by this REP obligation.
- Lines 129-136 only touch stack-value metadata tags, not GPR cells. ARM64 consumers at 23-95 use ARM64 register accessors and are unchanged.

Accessor contract, x86_sim_local_bpf.h:
- 542-549: READ_REG_PTR_INTO interprets a non-RSP stack-tagged raw cell as an entry-relative signed offset and materializes it with STACK_MATERIALIZE.
- 583-600: READ_REG_WIDTH_SHIFT_INTO adds the native entry base to a stack-tagged offset before exposing numeric register bits.
- 621-638: STORE_REG_CELL and WRITE_REG_PTR_TAG store the supplied representation directly, without conversion.
- 1462-1468: generic effective-address formation consumes the materialized pointer.
- 1688-1690: stack-value lookup consumes REG_VALUE as an entry-relative offset.

REP must retain the raw cell and add completed_count * width to it for writeback. Materialized addresses remain local to memory accesses. Zero-count REP preserves the raw value and tag. The existing oracle covers direct and dispatch forms, widths, stack origins and counts including zero.

Design sentence, kprog/docs/design.md:106-108: a once-verified, faithful ISA interpreter — specialized to the target program — turns “is P safe?” into an eBPF program that the verifier accepts or rejects via its ordinary abstract-interpretation analysis.
