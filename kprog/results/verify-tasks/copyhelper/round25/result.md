# Completed-position byte-copy candidate
Candidate 58187ab28d derives the byte-copy count from the final visited numeric-iterator position, initialized to -1 for an empty range, and uses the native bound as the iterator endpoint. Production change: kprog/formal/c/VerifierLoopShaping.h, six lines added and eight removed. Design sentence: a once-verified, faithful ISA interpreter specialized to the target program preserves native memory accesses and control flow.

The executable baseline/candidate comparison passed 25431 cases for bounds 0, 1, 2, 16, 255, 4094 and 4095, zero positions, recovered faults, overlapping memory, counts and destination bytes. check-copy.py models the numeric iterator's final visited value, including empty and early-stop ranges. The candidate retains per-byte recovered reads and the first-zero stop.

Two named still-refused arm64 Tracee requests were generated at 58187ab28d. bsame.py reported different against each most recent retained B. The shared index lookup found no retained candidate verdict; each claim authorized one first load on Spark1, and both results were added to the index. Verification-tool source: 42fcceacadeccb063f960d8a1beeaca6b036c403. Guest identity, contexts, generation identities, comparisons and compressed logs are attached.

- post-BGQq50: refused at B21889, 16777217 processed instructions, stack depth 416. The instruction is the destination byte store in VerifierLoopShaping.h:58.
- post-H1lcV9: refused at B16349, 16777217 processed instructions, stack depth 208. The nearby generated-source locations map to native 0x20dc (source address classification before the copy) and 0x20e4 (bound-minus-one calculation).

Tracing the predecessor post-H1lcV9 B20428 mapped its recovered 8-byte read to native 0x258c, ldr x9,[x8]. The surrounding native path then reads related pointers at 0x25a4, 0x25dc and 0x25f0. It follows the byte-copy loop at 0x2558-0x2574, whose last position is forced to zero at 0x25b4. The generator's arm64_counted_region_plan emitted zero numeric path iterators for this request: these outer paths are expanded native fragments. Changing the byte-copy return-count representation moves the observed processing-limit instruction but gains no acceptance.

Retained 43-request cohort counts, before -> after:
- arm64/tracee: 13/31 -> 13/31
- arm64/tetragon: 0/2 -> 0/2
- x86/tracee: 7/8 -> 7/8
- x86/tetragon: 0/2 -> 0/2
- Total: 20/43 -> 20/43

The candidate was saved, unlanded, at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper25-20261204T140958Z and its worktree removed. Earlier B verdicts remain recorded. The two present refusals are analysis processing limits; no P-side semantic defect was established.

Next step: start from this round's candidate.patch and instruction-mapping.txt, /workspaces/kprog-raw/copyhelper25/post-H1lcV9-native.json, and the retained objects under /workspaces/kprog-raw/copyhelper25/generated/. For post-H1lcV9 inspect arm64_l_20dc/arm64_l_20e4 and the preceding native-byte-copy recognition in kprog/verifier_shaping.py: the latest limit now precedes another copy fragment, while the prior 0x258c read belonged to expanded pointer traversal. For post-BGQq50 inspect numeric-iterator state convergence at the scalar destination store, rather than another completed-count formula. A bulk-helper candidate still needs the recorded first-zero, untouched suffix, page-fault and return-count correspondence before application.

All generation, transfer, collection and guest jobs completed. No infrastructure blocker or background verification job remains. The compiler-analysis limits remain open.
