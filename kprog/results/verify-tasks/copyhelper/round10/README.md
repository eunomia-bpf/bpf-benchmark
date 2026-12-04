# Parent-carried source facts for post-tOqwks

This receipt completes the input-chain investigation at source 7f5c4b7ab2. The compiler fix remains incomplete: no production change, candidate B generation, guest load, claim or landing occurred. The source snapshot and input contract identify the exact inspected artifacts. The named-cohort counts in counts.tsv retain round9's historical B observations; they are not a new census at the inspected source.

The native input chain in post-tOqwks-input-chain.txt is:

- a769c: x28=x0, the entry context; a8154 loads x19 and x23 from [x28,#8]. The handler source obtains dentry from PT_REGS_PARM2(ctx), calls get_dentry_path_str, and obtains the output from a per-CPU buffer map.
- a81b4-a81cc: x11 is read from [x19,#0x18] when the address test selects that read; the other arm assigns zero. The native parent-equality test controls whether traversal continues.
- a81d8-a81e4: x12=x19+0x20; x8 and x12 receive the qstr length/hash word and name pointer. The other address-test arm assigns zero to both. The bound calculation is ((qstr.len+1)&4095); the remaining buffer capacity is checked separately.
- a8220-a8224: the destination is the map lookup result x0 plus the masked buffer offset. a8228 tests source address bit 63. This is an address-class test, not an immutable-object or readable-range certificate.
- a822c-a8268: x14 starts at zero, x13=len-1, and each iteration loads one byte through x12, stores it through x8 and increments the count. A zero byte exits immediately. Reaching x13 instead takes a8188, which writes the final terminator. a8194-a81a0 updates the buffer state and assigns x19=x11 for the next component.

The corresponding source is vendor/bpf/tracee/pkg/ebpf/c/tracee.bpf.c:2607-2623 and common/filesystem.h:332-385. The existing native string implementation in vendor/bpf/native-helpers.h reads and stores one byte at a time, returning immediately after the first zero. The lowering's scalar-copy primitive in VerifierLoopShaping.h:42-63 models recovered bytes and returns both count and final byte. The emitted macro at verifier_shaping.py:2241 selects that primitive for a scalar source and map-value destination.

The metadata has version, prog_type, kernel_kfunc_context, maps and globals; prog_type=2 and kernel_kfunc_context=false. It contains no supplied per-dentry certificate about distinct source objects, current readable string extent, equality of length with the first-zero position, or preservation of those facts across parent loads. Kernel dentry provenance identifies the intended object type. This investigation does not establish a static certificate for those stronger facts and does not claim actual kernel dentries overlap the output buffer.

parent-overlap-semantics.c exercises the actual scalar-copy primitive and the observed field offsets in a synthetic host fixture. The fixture follows the input's parent pointer, then copies four bytes with destination one byte after source. Native sequential writes produce AAAA and count 4 / last byte 65; a bulk read produces ABCD. The case passed once. It is a primitive-level forward-overlap witness, not an actual kprobe input, a native address-bit-test execution, or a kernel behavior measurement. The four separate round9 semantic observations remain recorded there without a repeat run.

For a bulk helper writing L bytes, an early zero at j<L-1 leaves the native suffix j+1..L-1 untouched while the helper overwrites it. On a later read fault, the native recovered-zero exit retains its preceding writes while the bulk helper zeroes the whole destination. The kernel string helper also clears the entire destination on error (vendor/linux-framework/kernel/trace/bpf_trace.c:251-267). Parent traversal and the numeric length bound do not resolve either difference. A direct bulk substitution therefore needs additional proven facts or a representation that explicitly preserves the prefix and untouched suffix. No new input assumptions were added.

The retained post-tOqwks B observation remains a processing-limit refusal at B4744, processed=16777217, stack=344. post-tOqwks-retained-instruction.txt preserves its final instruction window. This is a complexity observation, not a newly established semantic error in P. The historical B and log remain at the paths in ../round9/retained-programs.tsv. No verdict was withdrawn or reconfirmed.

The design sentence observed is kprog/docs/design.md:569-571: represent observable operations faithfully in a form the checker can check. Production source is unchanged.

The new host semantic case can be built from the repository root with clang-18 -O2 -Wno-unknown-attributes -I . -I kprog/formal/c kprog/results/verify-tasks/copyhelper/round10/parent-overlap-semantics.c -o /var/tmp/kprog-tmp/copyhelper10/parent-overlap. Its recorded output is semantics.tsv.
