# xframe127: aligned native-stack release masks

The completed B at 5364e16c9c for post-0s9h2j was refused at B456912 after 16,777,217 processed instructions. It has 457,173 instruction slots and a 480-byte rounded frame chain. The existing indexed verdict was read once; this session performed no repeated ordinary load or diagnostic of that B. Verification source: 42fcceacadeccb063f960d8a1beeaca6b036c403.

BTF identifies the stop as upper_mask byte-prefix construction in the release helper. The last captured caller B67167 has endpoints -248 and -184; its BTF source text matches reconstructed generated line 5203 at P0x1553, the bpf_map_lookup_elem call. instruction-evidence.json retains the exact mapping.

Candidate 0d9a8cf0b7 adds an aligned-word path using bounded signed differences to select exactly the retired words. Clamping precedes those differences. Partial endpoints retain the byte-prefix calculation, and partial-word arenas retain their existing byte path. Independent retired-byte value domains and all unretired bytes remain unchanged. This follows design.md's faithful ISA interpreter specialization before ordinary static checking.

All 133 focused tests pass. The interval checks cover byte alignments, reversed and empty intervals, varied observed word patterns, distinct unchanged-byte patterns and signed extremes with undefined-behavior instrumentation. Standalone helper slots are 1531 -> 1939 across both paths and conditional jumps are 4 -> 5. The new aligned path uses whole-word masks. test-invocations.txt records the initial import configuration error and the corrected test invocation.

Counts before -> after: Tetragon named 0/33 -> 0/33, application 68/116 -> 68/116; Tracee named 0/19 -> 0/19, application 132/165 -> 132/165. These are retained census counts; candidate 0d9a8cf0b7 has no verdict at this receipt.

The predecessor worktree was saved and dropped. The current candidate remains unlanded while its single-request pipeline runs. The driver compares against retained B at 5364e16c9c, stops on bsame same or vindex retained/busy, loads a reserved changed B once, and records its verdict in the shared index. Raw evidence lives in /workspaces/kprog-raw/xframe127/. See result.md for PIDs, expected finish, worktree deadline and exact continuation.
