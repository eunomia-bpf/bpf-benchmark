Arm64 Tetragon entry-frame byte storage

Source commits (production, both originally unlanded):
- 6eba96a19eed6edb650e8e4923d1d4ce175016cc: combine saved fdadfcf6a6 grouped release and 734296b969 known-zero paths. Restored prerequisite and frame changes; 18 focused tests pass.
- de40d0527323eb721fa94d408d7bf6a749027572: reuse disjoint private spill bytes within aligned words; 59 shaping lines changed, 79 test lines added and 2 freeze rows added (127 additions, 13 deletions total). The default allocator remains available; the arm64 scalar-component path uses byte occupancy. Proved u32 cells use four bytes; 64-bit values stay aligned and disjoint. Address-taken cells keep their own storage. All 22 focused tests pass, including simultaneous 32-bit cells alongside arbitrary full-width values.

The combined B at 6eba96a19e is refused at B350/P0x4c, 589 processed instructions, an 8-byte write at fp-536. Its entire frame reaches fp-560. It differs from the retained fdadfcf6a6 B and was claimed, loaded once in a 16 GiB Spark guest, and durably indexed. Verification source: c65d03ba6587a59916d4e33853e8757c12664b10. The first refusal is a compiler spill of the preceding helper result, corresponding to original physical cell 458, split cell 527, packed cell 527 and LLVM physical slot 64. The adjacent native instruction is ldur w23, [x22, #63]; the spilled r0 value stays full width.

The measured lifetime graph has 309 private cells and 53 cells proved u32 by their local definitions. Narrowing followed by the existing word coloring keeps a 560-byte frame. The private-cell dead-store analysis removes zero stores; these diagnostic MIRs were not loaded. Byte occupancy lowers the frame to 516 bytes, a 44-byte reduction. Three address-taken objects consume 40 bytes. One 4-byte cell remains below fp-512: original cell 622, LLVM physical slot 62 at fp-516. Its defining value is r9 & 15, attached to native P0x620 (str x30, [sp, #80]). The two zero-path clones retain that cell's defining writes. Full state, direct-access lifetime scope, provenance rows, slot mapping and diagnostic measurements remain under /workspaces/kprog-raw/atetframe100 and in this receipt.

The half-storage B first-verdict sequence is not started. Generation began at 04:55Z; expected completion is 05:01–05:05Z.
Disposition: candidate saved and task worktree dropped; first load continuation uses retained generated B.
The load drivers stop at bsame same, claim retained (0) and busy (3); reserved (1) permits the one load. Generation alone has the 6 GiB process limit. Guest loads are outside it. The earlier fdadfcf6a6 refusal, this combined refusal, and each new verdict remain attached to their own B and source commits.

| Application / named scope | Accepted before | Accepted after |
| --- | --- | --- |
| Tetragon, post-BZEDvA | 0/1 | 0/1 at landed source |
| BCC, Cilium, Katran, OTel, Tracee | No named requests | No named requests |

The other fifteen requests keep their recorded verdicts without generation or reload. These are task counts, not an application census.

Background process IDs: {"finalizer": "508008", "generate": "502460", "mir-capture": "502461", "pipeline": "508864"}. Outputs: /workspaces/kprog-raw/atetframe100/half/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/gen.json, comparison.txt, claim.rc/claim.json, load-results.json, vlog.txt, pipeline-state.json and pipeline.done. The finalizer records a landed gain or saves/drops the task worktree and commits the completed receipt. Candidate objects and logs remain on persistent storage; saved source commits remain in the repository object store and worktrees-saved.

Exact next step: Inspect half/pipeline-state.json and pipeline.done without restarting generation or reclaiming a reservation. On completion, read load-results.json and summarize its log with coordinator/tools/vlog.py. If refused, map its first refusal through half-mir, then eliminate the remaining 4-byte cell 622: prove the saved r9 & 15 at native P0x620 congruent to an unchanged private stack-pointer root across its predecessor edges, preserving unknown paths and every environment read. The existing masked reconstruction requires a same-block root load and does not remove cell 622 even when run before zero-path cloning. If accepted but not landed, resolve the recorded landing error and land the saved candidate, then continue the other fifteen still-refused requests. If the sequence reports an error, inspect pipeline-error.txt and the existing claim and resume only the unfinished step.

Landing blocker: post-BZEDvA has no gained verdict at landed source; the measured candidate frame is 516 bytes.
