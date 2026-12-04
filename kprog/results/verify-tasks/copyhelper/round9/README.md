# Scalar-source copy representation facts

The requested bulk lowering remains blocked by missing source and first-stop facts. Production source is unchanged at the snapshot in source-snapshot.json. No candidate B was generated or loaded, and no production change was landed. This receipt records a semantic prerequisite investigation rather than a completed compiler fix.

The compiled scalar-copy-semantics.c harness invokes the actual arm64_sim_bpf_copy_scalar8 definition with a host helper stub. Its four passing cases check the native destination prefix, count, final byte and untouched suffix. Direct bulk reads match the nonzero count-bound case. They differ for a readable first zero, an unreadable suffix after a readable prefix, and a chunk starting in an unreadable range. The stub models helper whole-destination zero fill; it does not inject host page faults or run the guest checker. ARM64_SIM_L_UNSPECIFIED is fixed to zero, so these witnesses require no nondeterministic fallback choice. Kernel source vendor/linux-framework/include/linux/bpf.h:3381-3389 confirms the whole-destination zero fill after copy_from_kernel_nofault returns a negative value. Page-sized chunking alone does not preserve the untouched suffix of a first-zero loop.

For example, with a five-byte destination initially ZZZZZ and source AB\0DE, the native copy writes AB\0ZZ and returns count 3 / last byte 0. A five-byte bulk read writes AB\0DE. With an unreadable source suffix starting at position 2, native writes AB\0ZZ while the helper zeroes all five destination bytes. With an unreadable chunk start, native writes \0ZZZZ while the helper zeroes all five bytes. These are translation counterexamples; they do not establish a memory-safety defect in any named P.

The retained post-tOqwks native window in the round6 receipt has x12=x19+0x20, then ldr x12,[x12,#8], followed by a bit-63 test. post-tOqwks-source-predecessor.txt additionally identifies x19 loaded with x23 from [x28,#8], the map lookup, and the outer-loop update x19=x11. Neither an address-bit test nor the scalar tag establishes source-object separation, readability to the native stop position, or the absence of forward-overlap effects. A native byte copy may observe its preceding stores when destination overlaps a later source byte. Any wider read also needs an overlap proof. The existing readonly representation derives distinct immutable-object identity; that certificate does not extend to arbitrary scalar field loads.

The design sentence followed by preserving the existing lowering is kprog/docs/design.md:569-571: observable operations must be represented faithfully in a form the checker can check. No new runtime condition or refusal was added.

The retained round6/xframetr baseline covers 41 requests: 4 accepted, 31 processing-limit refusals, 3 stack-bound refusals, and 3 destination-range refusals. retained-programs.tsv keeps each B, log, instruction index and message; retained-vlog.tsv summarizes all 41 retained logs. The counts are this historical B cohort, not observations of freshly generated B at the snapshot. indexed-observations.json separately preserves all indexed accepted observations, including older accepted B for post-DdXTqg and post-HtW7P2. Those observations remain accepted at their own B/context. No earlier verdict was changed or reconfirmed.

To reproduce the semantic cases from the repository root:

```sh
mkdir -p /var/tmp/kprog-tmp/copyhelper9
clang-18 -O2 -Wno-unknown-attributes -I kprog/formal/c kprog/results/verify-tasks/copyhelper/round9/scalar-copy-semantics.c -o /var/tmp/kprog-tmp/copyhelper9/semantics
/var/tmp/kprog-tmp/copyhelper9/semantics
```
