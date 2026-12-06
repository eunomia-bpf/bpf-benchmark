Full-count subtraction and masked advance

Candidate e9d4d65fb2 follows design.md compilation pipeline step 2: specialize the faithful interpreter to P before ordinary static checking.

The recognizer matches a contiguous SHL c,2; SUB d,c; AND c,28; ADD c,a; ADD d,-12 sequence with distinct 32-bit low registers c,d,a. Instruction effects and source contexts are bound to the native proof bytes. Every instruction has no flag read. The final ADD defines all flags written by the preceding four instructions. Direct targets, computed targets, native function starts and return sites cannot enter the four interior instructions. Source tags for c and d must be exactly scalar. All other shapes retain ordinary instruction lowering.

Let C,D,A denote incoming unsigned words and M=2^32. Native subtraction produces D-(4*C mod M) modulo M. Four full-count subtractions in an unsigned 64-bit register, followed by a 32-bit write, produce D-C-C-C-C modulo M, which is equal. No cap is applied to C. The native masked value is ((4*C mod M)&28), equal to 4*(C&7). The unchanged ADD c,a therefore sees the same operands, and the unchanged ADD d,-12 sees the same operands and sets the same arithmetic flags. MOV r10d,c and subsequent DEC/JNE remain ordinary lowering. All registers, memory, and observable flags agree when the region exits.

The four BPF subtractions use an early-clobber destination constraint so the count input stays unchanged through every subtraction. Host lowering uses the same unsigned identity. The isolated BPF fixture compiles to four subtractions. The generated source selects this fold at P0x2379 once. native-premises.json records the seven source instructions P0x2379..P0x2387 and their image-bound register and flag effects.

Validation: 19 recognizer checks cover external entries, flag consumers, incomplete flag overwrites, overlapping advance registers, missing contexts, and pointer tags. 104676 arithmetic cases cover small counts, count 5, word boundaries, overflow, and random words. The first generated representative uses 504 frame bytes, rounded to 512 bytes.
