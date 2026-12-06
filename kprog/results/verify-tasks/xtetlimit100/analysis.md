The cef130f822 representative stopped at B31828, mapped through BTF line information to native P0x1d71. Its verdict records 16,777,217 processed instructions and a 504-byte frame. The second representative retained this same indexed verdict; no second load occurred.

The existing capture from the prior B records 889 normalized pre-instruction signatures at B37452/P0x21a4 and 74 cursor annotations, followed by one normalized annotation after the native mask. This is instruction evidence from that B, not a measurement of the current candidate.

The current lowering recognizes the immediate MOV EAX,R10D / AND EAX,1023 pair and a sole entry into the AND. It computes (base + advance) & 1023 for that first observer. For unsigned inputs, masking the sum to 10 bits equals addition modulo 2^32 followed by the native AND. The original AND remains for its flag calculation, and full cursor materialization remains at the later observer and loop exit. No runtime check, refusal, comparison or stack lifetime was added.

The exact emitted fragment compiles to eight instruction slots with zero conditional branches. Host comparisons cover 821,248 input pairs: every low 10-bit base, every advance 0..400, and both zero and rollover high bits. Recognition keeps 20 other variants on the general path, and the concrete trace checks cover 106,938 advances, 19,564 empty iterations and 6,710 early exits.
