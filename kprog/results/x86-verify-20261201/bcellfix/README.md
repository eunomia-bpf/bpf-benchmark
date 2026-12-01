# x86 Cilium: six programs refused at replay-504772546c, offline bisect (2026-12-01)

Result: the six refusals do not come from a stack cell losing a pointer type. They come from
P's eight-byte read of `jiffies_64`. No production code was changed.

Requests (corpus x86_kvm_corpus_20261201_172035_497709, kprog-verdicts/post-*): cil_lxc_policy
(ZKqgCu, TztHQI), cil_to_netdev (cMnunJ, RfQgIX, PyuQ7G), tail_handle_snat_fwd_ipv4 (7bhy3x,
JQno3I, lDNzGx), tail_ipv4_ct_egress (EN3R8x, MTQxi2), tail_ipv4_ct_ingress (8UQlcG, UDZwHw),
tail_nodeport_rev_dnat_ipv4 (dCOhmA, ifooDe). All 14 generated B sources reference
`&jiffies_64` (3 to 9 times); the verifier line is the same in each: a register holding the
kallsyms address of jiffies_64 (`r7 = 0xffffffffa3009a00`, a scalar constant, the typeless ksym)
is read with `rN = *(u64 *)(rN + 0)`, "invalid mem access 'scalar'". In dCOhmA the native
sequence is `mov rcx,[rip+jiffies_64]; mov rcx,[rcx]; shr rcx,8` (insn 0x3ef-0x3f9, 0x99e-0x9a8);
the register is never reloaded from the stack.

Bisect, regenerating B for dCOhmA (tail_nodeport_rev_dnat_ipv4) and EN3R8x (tail_ipv4_ct_egress)
with the generator tree taken by `git archive` at 04b0fe3ba4^ (before 5fe600ebc0's change),
04b0fe3ba4 (5fe600ebc0), 5221f0ef01 and e74c870632, each compiled with the
`trusted_specializer.compile_simulator` steps:

| generator | ghost cells dCOhmA / EN3R8x | calls to bpf_jiffies64 in the object (packet-bounds of image 504772546c) |
|---|---|---|
| before 5fe600ebc0 | 7 / 5 | 3 |
| 5fe600ebc0 | 7 / 5 (B text equal to before) | not compiled |
| 5221f0ef01 | 1 / 2 | 0 |
| e74c870632 | 1 / 2 | 0 |

The cells dropped by 5221f0ef01 (stack offsets -160, -152, -136, -192, -196, -188, -200, -120)
are stores of movabs constants, 32-bit loads and call results; none holds a pointer. The one
store that may hold a pointer (offset -56, tags scalar|map-value) keeps its cell (M(20)). The
analysis is sound for these requests.

What changed is the shape LLVM gives the jiffies read. The packet-bounds tool of the image
(`jiffies_helper_reads`, from 6ecb944f6c, built from the 504772546c source) rewrote the read
into a bpf_jiffies64 call only when the inline-asm load's argument is the `jiffies_64` global
itself. With seven cells the argument stayed the global (3 helper calls, no raw read). With the
cells gone the address goes through the read-recovery join and the pattern no longer matches:
0 helper calls, 3 raw reads, refused by the stock verifier.

Commit 58195ec653 (17:43Z) deleted `jiffies_helper_reads` (design, Boundary Rules: a form B
cannot represent faithfully is refused, not replaced). With the tool of that commit the old
seven-cell B is refused as well (object compiled with the current packet-bounds: 0 helper calls,
raw read of the ksym address). Keeping the cells would only bring back the replacement the
design removed, so no cell change is made. The six programs are refused at HEAD
because P reads `jiffies_64` by its symbol; this is the verifier's verdict on P's raw read.

Frames: bframe4 (process_event 416, filter_arg 360) stand unchanged; no generator file was edited.
