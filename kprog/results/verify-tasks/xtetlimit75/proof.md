Aligned partial scalar cache representation

The source analysis for post-13aOPX proves RSP=-280, scalar ESI, and a scalar old word at offset -216 before the four-byte store. The actual native instruction in the retained proof object is P0x227b; P0x227f is TEST RAX,RAX. The previous source-line mapping named P0x227f; the direct native-object decoding records the store at P0x227b. The retained B35105 index is unchanged.

The complete diagnostic contains 845833 retained instruction records. B35100 appears 1469 times. Its cache value has two interval classes after ignoring scalar identity numbers: [0,1] and [2^32,2^32+1]. B35105 R1 is always 0x690069900006660 and R2 is always 0x900000000. These operands update the scalar-cache tag nibble for native frame word 8; they do not distinguish captured paths. fp-96 holds the cached scalar value and fp-16 holds the packed tags. The semantic upper Boolean remains in untouched native frame bytes; its store is P0x22c2 (DWORD PTR [rsp+0x44], ESI). The lower store is P0x227b (DWORD PTR [rsp+0x40], ESI). The diagnostic ended at 16777217 processed instructions, with its retained last-instruction vicinity at B46388; this diagnostic does not replace the indexed B35105 verdict.

The candidate selects only an aligned 1-, 2-, or 4-byte scalar store whose complete incoming source word is proven scalar. It leaves invalidation, the architectural native-byte store and the live-frame condition in place. It saves a representative for the written width, rather than reconstructing an eight-byte representative from untouched bytes. A read of the saved width returns exactly the written value. Every other width reads the unchanged native bytes. Pointer stores and words without the scalar proof keep existing handling. It adds no native runtime predicate, refusal or semantic restriction.

For m=2^(8w)-1 the architectural new word is (old & ~m)|(value & m). Its width-w read is value&m; all other reads use that same architectural new word. check_narrow.py covers 164224 byte-store/read-width combinations including both incoming upper-Boolean values. The generator and standard checker provide the remaining code-generation and frame validation.

Design: compilation pipeline step 2 specializes the faithful interpreter I to P before ordinary static checking.

The actual cache macros passed 12288 checks over all supported narrow widths, four old-word patterns, byte values 0..255 and read widths 1/2/4/8. cache_check.c includes the candidate representation header directly.
