# Arm64 copy bounds and completed-count candidate results

The inherited candidate 34ded24ed5394b29b47e5eb43d21ffe39df92ac3 uses the native length as the numeric iterator endpoint. The continuation candidate 4cb50c611f tracks completed bytes at each destination store. Both preserve per-byte recovered reads, the first-zero stopping rule, destination bytes and the returned count. Candidate production changes are confined to kprog/formal/c/VerifierLoopShaping.h. The combined patch has five added and six removed production lines. Design sentence: a faithful ISA interpreter preserves observable memory accesses and control flow. Neither candidate landed: the two named requests gained no acceptance. Both commits and their patches are saved at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper23-20261204T135316Z.

The baseline/candidate semantic comparison passed 25431 cases for bounds 0, 1, 2, 16, 255, 4094 and 4095, zero positions, recovered faults, overlapping memory, counts and destination bytes. The saved check-copy.py and candidate24-semantics.log contain the executable comparison and result. This checks the iterator/count transformations; the existing bulk-helper counterexamples remain in ../copy-counterexamples.json.

The inherited round23 results were collected before this session: B at 34ded24ed5 for post-H1lcV9 refused at B13036 with 16777217 processed instructions and stack depth 208; B at 34ded24ed5 for post-BGQq50 refused at B27920 with 16777217 processed instructions and stack depth 416. Their comparisons, identities, contexts and logs are preserved here and under /workspaces/kprog-raw/copyhelper23/.

This session generated two B objects at 4cb50c611f. bsame.py reported different for each against its latest retained object. Each index claim permitted exactly one first load on Spark1. B at 4cb50c611f for post-H1lcV9 refused at B20428 with 16777217 processed instructions and stack depth 208. B at 4cb50c611f for post-BGQq50 refused at B42566 with 16777217 processed instructions and stack depth 416. Each result was added to the shared verdict index. No retained accepted request was generated or loaded. Verification-tool source: 508fd438b146880fc4b7de0b44b8087745cb7257. Guest, source and retained-object identities are attached.

Counts for the retained 43-request task cohort, before -> after:
- arm64/tracee: 13/31 -> 13/31
- arm64/tetragon: 0/2 -> 0/2
- x86/tracee: 7/8 -> 7/8
- x86/tetragon: 0/2 -> 0/2
- Total: 20/43 -> 20/43

The current refusals are static-analysis processing limits. No P-side semantic defect was established. The two candidate variants retain their own verdicts and object identities alongside earlier results. programs.tsv carries forward the 43-request receipt and updates the two inspected refused requests.

Next step: continue post-H1lcV9 from candidate24-generated/arm64_qemu_corpus_19700101_000002_713901-post-H1lcV9/trusted_arm64.bpf.o and verdicts24/arm64_qemu_corpus_19700101_000002_713901-post-H1lcV9.log.gz under /workspaces/kprog-raw/copyhelper23/. Its latest limit instruction maps to the recovered 8-byte native load in kprog/arm64/arm64_sim_local_bpf.h:1406, rather than the scalar byte-store primitive. Map that load to its native loop and examine kprog/verifier_shaping.py arm64_counted_region_plan before the next lowering change. For post-BGQq50, B42566 maps directly to the completed-count update following the byte store in kprog/formal/c/VerifierLoopShaping.h:58; start from its matching retained object and verdicts24 log. instruction-mapping.txt and native-instruction-evidence.txt record these source locations. Any bulk-copy representation still needs the exact first-zero, partial-write, count and page-fault correspondence demonstrated before application.

All generation, transfer, collection and guest jobs completed. The task worktree was saved and removed. No infrastructure blocker remains; the named compiler-analysis limits remain open.
