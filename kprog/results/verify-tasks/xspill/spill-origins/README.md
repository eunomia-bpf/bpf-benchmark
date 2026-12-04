# MIR spill origins for the frame-shape follow-up

The ten default B inputs are from the retained xspill worktree at 5906dd48b0. The files record LLVM 18 MIR immediately before prologepilog, after register allocation and before the existing x86 spill packing. Allocated object bytes and the final maximum frame access are separate measurements.

Every spill-slot is counted once in first-store-sources.tsv, using the value at its first static store. The per-request JSON also records the number of stores and every other producer category observed for that slot. Reused slots can carry several kinds of values. The complete-slot category sets below show that reuse explicitly.

Physical-register definitions are followed within the current machine basic block. INLINEASM register definitions are recorded; identity ties preserve their input value. Incoming block values remain marked as such. A debug location supplies its embedded IR candidates and generated-source line. For arithmetic, the originating IR block, opcode and literal select additional candidates; candidate_operand_definitions gives their IR operands. Several matches remain several candidates. The records describe the available provenance without selecting an unproved SSA identity.

The additional incoming_reaching_definitions fields trace physical-register definitions backwards through all recorded MIR predecessor edges, stopping at a definition and recording all reaching endpoints. incoming_definition_registry retains each endpoint's machine instruction and debug-location IR candidates once. A set of endpoints can contain several values; the trace retains that set.

## Input for xframe20

- The incoming-value trace resolves post-Gx6qG2's 472 allocated bytes to constant 0/1 endpoint sets. A further 288 bytes have first-store literal 1, within its 340-byte first-store constant family. post-JnVyYp has 1672 first-store bytes with literal 1, within its 1720-byte constant family. These counts identify stored values and their candidate definitions; the per-slot store histories preserve later values and joins.


- x86 Tracee post-MtIuQx: 636 spill bytes across 81 slots. AND results account for 312 first-store bytes (160 register-mask + 152 immediate-mask). post-cFmuAG: 632 bytes across 81 slots, with 336 first-store AND-result bytes (176 + 160). The largest complete-slot set contains only AND_ri/AND_rr producers: 200 bytes and 216 bytes respectively.
- post-MtIuQx slot 662 first stores an 8-byte result of AND_rr with mask 4222124650659840 (0x000f000000000000). Its original IR block 69787 contains candidates %69811 = and i64 %64668, 4222124650659840, %69835 using %64669 and %69858 using %59608. These operands are phi values. The retained JSON contains all candidates, their defining IR and the machine lines. post-cFmuAG slot 676 has the corresponding high-nibble mask -1152921504606846976; candidates %72369/%72394 use %67001/%67002.
- x86 Tetragon post-JnVyYp: 7416 spill bytes across 1653 slots. First-store sources: constants 1720, OR_rr_32 1248, AND_rr_32 1236, incoming block values 1072, AND_ri_32 1016. Complete-slot sets containing only constants account for 1628 bytes; only AND_ri_32 accounts for 992; only OR_rr_32 accounts for 884; AND_ri_32/AND_rr_32 accounts for 788. These are the largest measured spill-value families.
- x86 Tetragon post-Gx6qG2: 1108 spill bytes, with 640 first-store bytes arriving from another machine block and 340 from constants. post-EFJCpH: 680 bytes, with 264 incoming, 164 AND_ri_32 and 120 constants.
- arm64: each pilot spills 40 first-store bytes from volatile kprog_unspecified_input loads. The ADD_ri first-store family contributes 176 bytes for post-zxouP5, 96 each for post-TNNfTY/post-X3O2c5 and 40 each for post-RMTm3H/post-bVURI0. For example, post-RMTm3H slot 102 follows IR %171 = getelementptr inbounds i8, ptr %150, i64 16. Its unspecified-input slot 96 follows IR %98 = load volatile i64, ptr @kprog_unspecified_input.

The next source-shape investigation starts from these mask-result, constant, pointer-offset and initial-register value families, using the per-slot witnesses. Compiler-option selection continues in the parent receipt. This receipt changes production by 0 lines and leaves every retained verdict attached to its B.

### post-EFJCpH (x86)

First-store sources by allocated bytes: incoming-block-value 264, computed-AND_ri_32 164, constant 120, computed-ADD_ri 32, computed-ADD_ri_32 20.

Largest complete-slot store-category sets: `computed-AND_ri_32,computed-OR_rr_32,constant` 56, `incoming-block-value` 48, `computed-AND_ri_32,computed-OR_rr_32,constant,incoming-block-value` 48.

Incoming first-store values traced through predecessor blocks, by allocated bytes and the complete reaching-definition category set: `constant` 80, `computed-ADD_ri` 72, `unspecified-input-load` 24, `computed-COPY` 24, `computed-SRA_ri` 24.

### post-Gx6qG2 (x86)

First-store sources by allocated bytes: incoming-block-value 640, constant 340, unspecified-input-load 32, computed-ADD_ri 24, computed-AND_ri 16.

Largest complete-slot store-category sets: `incoming-block-value` 264, `computed-AND_rr_32,computed-OR_rr,incoming-block-value` 104, `computed-AND_ri_32,computed-OR_rr_32,constant` 88.

Incoming first-store values traced through predecessor blocks, by allocated bytes and the complete reaching-definition category set: `constant` 472, `computed-ADD_ri` 104, `computed-OR_rr` 24, `computed-SRA_ri` 16, `computed-COPY,constant` 8.

### post-JnVyYp (x86)

First-store sources by allocated bytes: constant 1720, computed-OR_rr_32 1248, computed-AND_rr_32 1236, incoming-block-value 1072, computed-AND_ri_32 1016.

Largest complete-slot store-category sets: `constant` 1628, `computed-AND_ri_32` 992, `computed-OR_rr_32` 884.

Incoming first-store values traced through predecessor blocks, by allocated bytes and the complete reaching-definition category set: `computed-AND_rr_32` 712, `computed-AND_rr` 80, `computed-AND_ri` 56, `computed-OR_rr_32` 56, `computed-ADD_ri` 40.

### post-MtIuQx (x86)

First-store sources by allocated bytes: computed-AND_rr 160, computed-AND_ri 152, incoming-block-value 120, constant 88, computed-ADD_ri 16.

Largest complete-slot store-category sets: `computed-AND_ri,computed-AND_rr` 200, `computed-AND_ri,computed-AND_ri_32,computed-SRL_ri_32` 40, `computed-AND_ri,computed-AND_ri_32,computed-AND_rr,computed-SRL_ri_32` 24.

Incoming first-store values traced through predecessor blocks, by allocated bytes and the complete reaching-definition category set: `computed-COPY,constant` 40, `unspecified-input-load` 24, `computed-OR_ri_32,constant` 8, `computed-AND_ri,computed-AND_rr,computed-COPY,computed-LDD,computed-OR_rr,constant` 8, `computed-COPY,computed-LDD` 8.

### post-RMTm3H (arm64)

First-store sources by allocated bytes: unspecified-input-load 40, computed-ADD_ri 40, incoming-block-value 32, function-argument 8.

Largest complete-slot store-category sets: `incoming-block-value` 32, `computed-ADD_ri,incoming-block-value` 24, `incoming-block-value,unspecified-input-load` 16.

Incoming first-store values traced through predecessor blocks, by allocated bytes and the complete reaching-definition category set: `computed-SRL_ri,constant` 8, `computed-ADD_ri,computed-LDD` 8, `inline-asm-result` 8, `computed-COPY` 8.

### post-TNNfTY (arm64)

First-store sources by allocated bytes: incoming-block-value 104, computed-ADD_ri 96, constant 72, unspecified-input-load 40, register-copy 16.

Largest complete-slot store-category sets: `computed-ADD_ri` 64, `computed-ADD_rr,computed-KILL,computed-OR_rr,computed-SRL_rr,constant,incoming-block-value,inline-asm-result,memory-load,register-copy,stack-reload,unspecified-input-load` 32, `computed-ADD_ri,constant,incoming-block-value` 24.

Incoming first-store values traced through predecessor blocks, by allocated bytes and the complete reaching-definition category set: `constant` 24, `constant,inline-asm-result` 16, `computed-ADD_ri,computed-COPY` 16, `computed-COPY,constant` 16, `computed-COPY,computed-SRL_ri,constant` 8.

### post-X3O2c5 (arm64)

First-store sources by allocated bytes: computed-ADD_ri 96, incoming-block-value 84, constant 68, unspecified-input-load 40, function-argument 8.

Largest complete-slot store-category sets: `computed-ADD_ri` 72, `computed-ADD_rr,computed-KILL,computed-OR_rr,computed-SRL_rr,constant,incoming-block-value,inline-asm-result,memory-load,register-copy,stack-reload,unspecified-input-load` 24, `constant,incoming-block-value` 20.

Incoming first-store values traced through predecessor blocks, by allocated bytes and the complete reaching-definition category set: `constant` 12, `constant,inline-asm-result` 8, `computed-LDD,computed-SRL_ri,constant` 8, `computed-COPY,computed-SRL_ri,constant` 8, `computed-SRL_ri` 8.

### post-bVURI0 (arm64)

First-store sources by allocated bytes: unspecified-input-load 40, computed-ADD_ri 40, incoming-block-value 32, function-argument 8, constant 8.

Largest complete-slot store-category sets: `incoming-block-value` 32, `computed-ADD_ri,incoming-block-value` 24, `incoming-block-value,unspecified-input-load` 16.

Incoming first-store values traced through predecessor blocks, by allocated bytes and the complete reaching-definition category set: `computed-ADD_ri,computed-LDD` 8, `inline-asm-result` 8, `computed-COPY` 8, `computed-LDD` 8.

### post-cFmuAG (x86)

First-store sources by allocated bytes: computed-AND_rr 176, computed-AND_ri 160, incoming-block-value 112, constant 56, unspecified-input-load 24.

Largest complete-slot store-category sets: `computed-AND_ri,computed-AND_rr` 216, `computed-AND_ri,computed-AND_ri_32,computed-SRL_ri_32` 32, `computed-AND_ri,computed-AND_rr,computed-SRL_ri_32` 24.

Incoming first-store values traced through predecessor blocks, by allocated bytes and the complete reaching-definition category set: `computed-COPY,constant` 32, `unspecified-input-load` 16, `computed-COPY,computed-LDD,computed-OR_rr,constant` 8, `computed-SRL_ri_32,constant` 8, `computed-SRL_ri` 8.

### post-zxouP5 (arm64)

First-store sources by allocated bytes: computed-ADD_ri 176, unspecified-input-load 40, constant 28, function-argument 8, incoming-block-value 8.

Largest complete-slot store-category sets: `computed-ADD_ri` 104, `unspecified-input-load` 16, `computed-ADD_ri,constant` 16.

Incoming first-store values traced through predecessor blocks, by allocated bytes and the complete reaching-definition category set: `computed-COPY,computed-LDD,computed-SRL_ri,constant` 8.
