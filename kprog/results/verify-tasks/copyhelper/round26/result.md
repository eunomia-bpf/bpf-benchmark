# Independent byte-copy cursor range candidate

Candidate f70991a64b05e2d5f99bcf82e23dc7284b68ee0c adds four lines to kprog/formal/c/VerifierLoopShaping.h. The iterator visits [0,4095); the existing x86 cursor representation is applied to arm64 by materializing the cursor and its modulo-4095 range independently before the destination store. The operation is the identity on every visited position. Native reads, recovered-byte choices, writes, first-zero stop, final byte and count remain as before. Design sentence: a once-verified, faithful ISA interpreter specialized to the target program preserves native memory accesses and control flow.

The executable baseline/candidate semantic comparison passed 25431 cases, covering bounds 0, 1, 2, 16, 255, 4094 and 4095, first-zero positions, recovered faults, overlap, return counts and destination bytes. The two named still-refused requests were generated at this source commit. bsame.py reported different against each most recent retained B; index lookups found no retained candidate verdict. Each claim authorized one first load on Spark1, and both results were added durably to the verdict index. Verification source: 42fcceacadeccb063f960d8a1beeaca6b036c403. Generation, comparison, context, guest identity and compressed checker evidence are attached.

- post-BGQq50: refused at B35607, 16777217 processed instructions, stack depth 416. The generated source maps this instruction to native 0x2650, ldr x25,[x8], in expanded register-tag handling for a recovered pointer read.
- post-H1lcV9: refused at B21765, 16777217 processed instructions, stack depth 208. The generated source maps it to native 0x2618, ldr x14,[x13,#8], after an eight-byte recovered read.

The observed processing-limit instructions now map to expanded pointer-read fragments. Both requests have zero emitted numeric path iterators. No source-semantic defect was established by these results. The earlier B verdicts remain recorded with their source commits.

Retained named-cohort counts, before -> after:
- arm64/tetragon: 0/2 -> 0/2
- arm64/tracee: 13/31 -> 13/31
- x86/tetragon: 0/2 -> 0/2
- x86/tracee: 7/8 -> 7/8
- Total: 20/43 -> 20/43

The candidate gained no acceptance and was saved, unlanded, at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper26-20261204T170357Z; the task worktree was removed. Production delta: four added lines. Receipt changes contain the semantic case program, source mappings, contexts and results.

Next step: investigate state growth through the expanded recovered-pointer fragments at post-H1lcV9 native 0x2618 and post-BGQq50 native 0x2650. Start from this round's native-mapping.txt, instruction-mapping.txt, post-H1lcV9-native.json, post-BGQq50-native.json and candidate.patch; current B are retained under /workspaces/kprog-raw/copyhelper26/generated/. The relevant generator code is arm64_counted_region_plan and append_bounded_copy in kprog/verifier_shaping.py, with byte-copy state in kprog/formal/c/VerifierLoopShaping.h. The recorded limit is no longer at the scalar destination store or at native 0x20dc/0x20e4. A further transformation needs the exact native entry, exit and value correspondence for the expanded fragments.

Generation, transfer, guest verification, collection and verdict indexing completed. No infrastructure blocker or running background job remains. The compiler processing limits remain open.
