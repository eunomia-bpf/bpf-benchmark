# post-p6yvsV packet-bound continuation

The candidate retains recognized headlen guard branches instead of fusing them into generic CMP/branch emission. The comparison's standard lowering preserves NZCV, and the existing guard emits its bounded data pointer at the native branch. The rendered branches are post-JtM20y 0x6c and 0x12c, and post-p6yvsV 0x30, 0xa8 and 0xac.

The newly generated post-JtM20y is accepted, processed 6740, stack 248. The newly generated post-p6yvsV is refused at B2640, processed 2439, stack 96: R1 offset is outside of the packet. B2640 is the one-byte load at packet offset 16, generated C line 568, P 0x288.

P 0x98 loads len/data_len, 0x9c loads data, and 0xa0 computes headlen in w9. P 0xa4/0xa8 reaches 0xc0 with headlen >=16. The path 0xc0/0xc4/0xc8 preserves w9 and x8 and branches to 0x278. P 0x278/0x27c falls through with headlen <=17. P 0x280/0x284 falls through with headlen !=16. Thus the load at P 0x288 has 17 bytes on this path. B retains a packet pointer with range 16 at B2640, while the scalar headlen tests remain separate. This is missing translation range information, not an established P-side refusal.

Next: extend skb_headlen_guards to carry this same headlen/data provenance through the already guarded direct branch path and its subsequent comparisons, including P 0x278/0x280. Preserve both target and fallthrough facts and flag semantics, reject clobbered provenance, and map the later P 0x2b0 path as part of the same packet-bound problem. Start with the saved three-insertion/one-deletion candidate.patch; it fixes the skipped guard initialization but is not landed because the accepted count did not increase.
