# Stack slot evidence

Retained B from c5c11908bf has a 536-byte deepest local. B14225 first writes -520; B14229 writes -528; B14233 writes -536. All three hold eight-byte conditional-update temporaries. At each selected address the temporary contains the new source value; on the other edge it contains the previous representative. Subsequent native stack accesses need the selected representative.

| B slot | Selected byte index | Representative | Native entry-SP offset | Previous B slot |
|---|---|---|---|---|
| -520 | 88 | cell 6, native word 11 | -184 | -400 |
| -528 | 80 | cell 5, native word 10 | -192 | -408 |
| -536 | 72 | cell 4, native word 9 | -200 | -416 |

The generated layout has stack bias 272 and 272 source bytes. Native P writes those cells at SP+88, SP+80, SP+72. P0x5a8/0xcdc load x9 from [x8+40] before P0x5ac/0xce0 stores SP+88. P0x5a0/0xcd4 load x9 from [x8+32] before P0x5a4/0xcd8 stores SP+80. P0x598/0xccc load x9 from [x8+24] before P0x59c/0xcd0 stores SP+72. P0x1284/0x1288 also write zero to these words. Complete machine-derived writes and neighboring source instructions are retained in native-slot-writes.json and native-slot-values.json.

The first candidate packed tags after sixteen independent cells and reduced the frame to 512 bytes. The second candidate restored the established twenty-cell tag layout and used a volatile lvalue for the selected representative assignment. This stores the same value to the same representative before subsequent selections and reduces the complete frame to 456 bytes. Its production diff against the starting master is one changed representative-assignment line plus one internal-linkage line for the outlined copy function. Neither candidate changes P bytes or checker rules.

Offline disassemblies and debug evidence: /workspaces/kprog-raw/copyhelper46/{prior-disassembly.txt,prior-debug.txt,candidate-disassembly.txt,candidate-b-disassembly.txt}. The retained frame refusal is /workspaces/kprog-raw/copyhelper43/verdicts-arm64/arm64_qemu_corpus_19700101_000002_713901-post-7iw23e.log.gz.
