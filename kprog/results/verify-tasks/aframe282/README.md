# aframe282: pre-layout frame measurement for post-5VMIVk

The retained typed input at faa2c4586c reaches machine frame layout. The pre-layout machine dump contains 409 frame objects totaling 4,536 bytes, across 386,986 blocks and 5,496,535 machine instructions. The compiler reports the configured backend stack limit at generated line 35606, native boundary arm64_l_27f8. This step produced no B and added no checker verdict.

The preceding generation took 6,935.862 seconds with 5,727,352 KiB peak RSS. Its MIR capture stopped in serialization. Extracting only the named function took 9.900 seconds; its capture also stopped in MIR Printing Pass, specifically YAML block-scalar serialization, after 214.702 seconds with 5,758,884 KiB peak RSS. A streaming pre-prologepilog pass dump on the exact retained module completed in 303.304 seconds with 5,767,868 KiB peak RSS and compiler exit status 1. The 6 GiB allowance, allocator, BTF input, backend allowance and source semantics were kept. Frontend generation was not repeated.

The largest machine objects are FI1371 (760 bytes), FI1358 (512), FI1351 and FI1352 (248 each), FI1279 (216), FI0 (128), and FI1369 (80). The machine printer does not report spill-slot classification or assigned offsets. The retained LLVM module has 1,372 allocations totaling 12,030 bytes in the entry and one 8-byte allocation in the helper; these are distinct stages. FI1371 corresponds by allocation position and size to the retained module's 760-byte aggregate, whose direct users include 236,291 GEPs, including 9,396 nonconstant-offset GEPs, two lifetime intrinsics and one store. The machine object has 241,157 references. Its first reference is instruction 673, block 0, dump line 12583; its last is instruction 5496524, block 386980, dump line 7451200.

The CFG analysis computes a backward fixed point over the machine successors, using whole-object direct stores as definitions and partial stores as uses. Lifetime markers are excluded. Address-forming or unclassified references conservatively retain the object throughout the function. Under that assumption 408 objects (4,534 bytes) remain pinned; the conservative peak is 4,536 bytes. The 26 instructions attributed to line 35606 and the 63 nearby instructions at lines 35594/35597 all have a conservative 4,534-byte live set. This approximation is not a measured overlap lower bound or a frame-offset assignment. The complete per-object block ranges and boundary live sets are in mir-liveness.json. Diamond/loop, whole-store, partial-store, address-formation and debug-line fixtures passed.

Candidate 09d096097283c36810f81059a7964fc8f95a41a1 streams diagnostics while emitting the object once, retaining the exact typed input and compilation return code. Its fixture produced identical object bytes including BTF with capture enabled and disabled, and retained a valid compressed pre-layout dump when an 8,192-byte fixture frame stopped emission. The candidate is unlanded because the named request gained no acceptance. The eleven preceding candidates were restored before this commit; candidate-commits.tsv records the complete local chain. Both task worktrees were saved and removed. Their preserved patches are under /workspaces/kprog-raw/worktrees-saved/kprog-aframe281-20261207T061042Z and kprog-aframe282-20261207T061705Z.

| Application | Before | After |
| --- | ---: | ---: |
| bcc | 23/23 | 23/23 |
| cilium | 28/28 | 28/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| tracee | 140/169 | 140/169 |
| Total arm64 | 264/349 | 264/349 |
| Named post-5VMIVk | 0/1 | 0/1 |

Counts are inherited from aframe281; this step adds zero verdicts. No B exists for comparison, rounded call-chain measurement, indexing or a guest load. No claim was taken.

Raw outputs, diagnostic drivers and analysis sources are in /workspaces/kprog-raw/aframe282/. The full machine dump is before-prologepilog.log.gz; its diagnostics remain in that file, emission-summary.json and emission-diagnostics.json.gz. The original exact typed input remains at /var/tmp/kprog-tmp/aframe281/codegen-capture/codegen-input.bc, SHA256 c23d86398502714cc9630b12b3b3a7d621f38d761b23c36f3b94b80a0c8b178e. That is a compiler intermediate on container scratch; the logs and measured records are on persistent storage. The extracted entry.bc is a diagnostic build product and is no longer needed. All started jobs have finished.

Next: restore the saved chain ending 09d0960972 in one new task worktree. Reuse the retained typed input for pointer-origin/byte-range analysis of FI1371 and the indirect frame references at line 35606. Resolve the 9,396 nonconstant-offset GEPs and distinguish pointers stored in the aggregate from scalar fields before selecting rematerialization or region-local storage at arm64_l_27f8. Implement the measured reduction with the original P semantics and BTF retained, then generate only post-5VMIVk. An emitted B needs rounded direct-call chains at most 512 bytes, bsame.py against the most recent retained B, then vindex claim and one first 16 GiB guest load only for reserved/different B. Land on a named gain. The current blocker is frame storage; a storage reduction has not been implemented or established by this conservative liveness result.
