# x86 affine copy-length range diagnosis

This step diagnoses post-GZE1UT from the 20261203T1140Z census (receipt commit 34201beeb3). It preserves all 17 named decisions in baseline.tsv. vlog-summary.tsv was read before the local register-state excerpts. No new B was generated or loaded in this step.

| Application | Named accepted before | Named accepted after | Named refused before | Named refused after |
|---|---:|---:|---:|---:|
| tracee | 0/15 | 0/15 | 15 | 15 |
| tetragon | 0/2 | 0/2 | 2 | 2 |

These are retained counts at the named census, not a new application census. That census has Tracee 39/165 accepted/loaded and Tetragon 50/116, with one separate Tetragon generation error. No whole-application count changed in this step.

## post-GZE1UT: B-side affine length bound

Loaded B generation commit: 8057f7356d2db4a8a41edbfcddecb10fa30836e2. Verification utility commit: c6db3ef927932077af2c9cbe7b9507c483d222f9. The census generation commit is 10bc606d7d8e499568df55f2004dc3906a2ffda0; its canonically unchanged B retained the earlier decision. Exact object and log locations are in baseline.tsv.

The stock checker refuses B39631, an eight-byte store into event_data_map (value size 32536). The register state at B39332 gives a map pointer with fixed offset 137 and variable offset 1..32000. B39630 adds the loop index 392; the maximal store address becomes 32529, and an eight-byte store extends one byte past the value. It processed 38538 instructions with stack depth 424.

The loaded native proof object's instruction at 0x1ca7 is `mov QWORD PTR [rdi+rax],rdx`. Its loop backedge at 0x1cb5 is `jbe 0x1ca0`. The retained BTF source records connect B39631 to the store macro at generated-C line 7112, and B38934 to that exact native backedge. post-GZE1UT.mapping.tsv preserves this correspondence. The original capsule's input request.native.o has the same store at 0x1cb7 and backedge at 0x1cc5; its SHA-256 is 5ceec559630627a7cac8cb51cf84f10762af566ac467610d635ade9c90416594. The loaded native proof object uses the linked offsets above.

The first lost fact is the copy length, before the sum guard:

- P 0x1c35: `lea eax,[rbx-0x6f]`.
- P 0x1c38: `cmp eax,0xffffff92`.
- P 0x1c3b: `jb 0x1ed7` exits the copy path.

On the surviving path, unsigned 32-bit `(EBX - 111) >= 4294967186` is exactly `1 <= EBX <= 110`. B27616 copies the native length from R6 into W1; B27617 subtracts 111 and B27620 checks the translated condition. The checker narrows the derived W1 to 0xffffff92..0xffffffff. At B27625 the original length, copied from R6 to R0, remains 0..0xffffffff. The inverse affine range was lost before the loop. The length subsequently spills to fp-344; loop backedges continue to carry an upper bound of 0xffffffff, permitting the index to reach 392 in the checker state.

P also checks the existing offset (0x1c49/0x1c4f), computes offset+1, and checks offset+1+length <=32000 (0x1c64/0x1c68/0x1c6f). With the original length restricted to 1..110, this addition cannot wrap. These are existing P checks. This request is a B-side range representation problem; this step records no P-side defect.

post-Gx7hFK, post-ei9IjK, post-fQC7PG, post-i1uoaS and post-y674rb share B39631 and 38538 processed instructions. Canonical comparisons against post-GZE1UT report different executable sections, so they remain individual requests requiring their own mapping and changed-B decisions. The other eleven named requests remain pending diagnosis. No request is marked complete by a shared error string.

## Next step

Implement the x86 unsigned affine interval guard in pass 2 of kprog/verifier_shaping.py, using the existing LEA/CMP/JB semantics to keep the original length's range visible. Start from post-GZE1UT.P.txt and post-GZE1UT.B.txt, then kprog/x86/trusted_specializer.py and its existing compare/branch fusion. Preserve 32-bit wrap behavior, destination EAX, flags, and both branch targets. Generate a candidate for post-GZE1UT in a task worktree. Compare it with the retained object using bsame.py and load changed B once through kprog/verify. Continue with the five related requests after the representative candidate.

Production changes: 0. New load attempts: 0. Completed diagnosis: 1. Accepted or P-side-complete requests: 0/17. External blockers: none. Implementation and per-request verification remain.
