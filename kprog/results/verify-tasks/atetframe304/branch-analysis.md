atetframe304: captured branch resumptions for post-JJoagQ

Retained B at 4a96fb14c5 remains refused at B54697 / P0x1b3c after 2,942,453 processed instructions, with 65,537 jumps and a 416-byte frame. Diagnostic analysis.rc is 0. The rotating capture holds 1,516,300 instruction records and 6,115 distinct instruction indices. Counts below describe resumed branch states captured in that window; they do not measure peak pending depth.

| B | P | captured resumptions | safe resumptions | differing tracked forms after scalar-id normalization |
|---|---|---:|---:|---|
| 8061 | 0x1a54 | 2056 | 1542 | R0: 2, R2: 514, fp-280: 514 |
| 8150 | 0x1aa4 | 2056 | 2039 | R3: 17, fp-280: 17 |
| 8014 | 0x1760 | 1186 | 0 | R0: 2, R1: 2, R4: 3, R5: 514, R7: 514, fp-192: 2, fp-200: 2, fp-344: 514 |
| 7999 | 0x1760 | 1182 | 0 | R0: 2, R3: 514, R4: 514, R5: 512, fp-192: 2, fp-200: 2, fp-264: 514, fp-344: 514 |
| 8059 | 0x1a50 | 1028 | 0 | R0: 2, R2: 514, R7: 513, R9: 2, fp-280: 514 |
| 8056 | 0x1a4c | 1028 | 0 | R0: 2, R2: 514, R7: 513, R9: 2, fp-280: 514 |
| 8135 | 0x1a94 | 1028 | 0 | R0: 2, R2: 2, R3: 1028, R7: 513, R9: 2, fp-280: 514 |
| 15158 | 0x1a48 | 1028 | 0 | R0: 514, R1: 2, R2: 2, R3: 514, R7: 513, fp-184: 1028, fp-264: 2, fp-280: 514, fp-416: 514 |
| 15144 | 0x1a30 | 1028 | 514 | R0: 514, R7: 513, fp-184: 514, fp-280: 514, fp-416: 514 |
| 5448 | 0x199c | 1024 | 0 | R2: 1024, fp-344: 512, R4: 513, R5: 1023 |

B8061 / P0x1a54 and B8150 / P0x1aa4 are native byte-tail tests. Their fp-280 pointer offsets differ across eight-byte bands, including 0..7, 8..15, and 16..23. B7999 and B8014 / P0x1760 lower `subs w8,w23,w1`; fp-344 also differs across bands such as 3472..3479, 3480..3487 and 3488..3495. B8014 includes negative subtraction intervals such as -7..-1. The native result is subsequently read by `and w2,w8,#0xfff` and the byte-tail bit tests. The conditional branch consumes signed LE; the next comparisons at P0x1770 and P0x17f0 replace NZCV.

The selected change fuses adjacent SUBS and B.LE using captured operands before writeback. The existing macro preserves modulo-32 subtraction and all NZCV values, and direct branch entries retain their independent lowering. The native byte-tail tests and live offsets remain intact. Full sample values and counts are in branch-evidence.json; addresses are matched to the retained proof object in native-instruction-evidence.json.
