# OTel native divisor width evidence

The measured-cause step for post-Odott1 is complete. The retained native object shows a byte load at offset 35. Its divisor range is 0..255.

At P0xa81, bytes `41 0f b6 77 23` encode `movzbl 0x23(%r15), %esi`: read 8 bits, zero-extend into 32-bit ESI, and clear RSI[63:32]. The displacement 0x23 is decimal 35. There is no arithmetic addition to the byte. RSI carries the loaded byte unchanged to both division sites.

P0xa86 copies the dividend into RDX; P0xa89 shifts RDX by 32; P0xa8d selects the 32-bit division arm using that result. P0xa93 clears EDX before P0xa95 (`48 f7 f6`, 64-bit DIV RSI). The alternate arm clears EDX at P0xbc8 and executes P0xbca (`f7 f6`, 32-bit DIV ESI). Neither path checks the divisor. Both permit a native division fault when the byte is zero.

The ordinary request schema gives ruby_procs a writable map value containing the byte field. It supplies no nonzero field invariant. The measured native instructions therefore establish 0..255, rather than 35..290 or an 8-bit wrapped sum. No lowering change follows from the proposed addition-width hypothesis.

| Application | Named requests | Accepted before | Accepted after |
| --- | ---: | ---: | ---: |
| OTel | 1 | 0 | 0 |

These are the named-cohort counts. B at 123f142fa3 remains refused at B2896, with 791 processed instructions in its retained log. Records.json preserves that B, source commit and log. Evidence.json binds the native proof object hash and exact instruction bytes; the raw disassembly is /workspaces/kprog-raw/xscalarmem19/native-instructions.txt.

Production changes: 0. Generations: 0. Comparisons: 0. Loads: 0. Claims: 0. A source change, freeze opening, or production landing is unnecessary for this measured-cause result.

Next step: retain this verdict in the coordinator census and select another still-refused compiler problem. Start from evidence.json and records.json for this request; a future nonzero-divisor proposal requires an established input contract. No task jobs or active claims remain.
