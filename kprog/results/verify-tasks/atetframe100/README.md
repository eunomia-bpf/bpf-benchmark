Arm64 Tetragon entry-frame byte storage

Source commits (production, both originally unlanded):
- 6eba96a19eed6edb650e8e4923d1d4ce175016cc: combine saved fdadfcf6a6 grouped release and 734296b969 known-zero paths. Restored prerequisite and frame changes; 18 focused tests pass.
- de40d0527323eb721fa94d408d7bf6a749027572: reuse disjoint private spill bytes within aligned words; 59 shaping lines changed, 79 test lines added and 2 freeze rows added (127 additions, 13 deletions total). The default allocator remains available; the arm64 scalar-component path uses byte occupancy. Proved u32 cells use four bytes; 64-bit values stay aligned and disjoint. Address-taken cells keep their own storage. All 22 focused tests pass, including simultaneous 32-bit cells alongside arbitrary full-width values.

The combined B at 6eba96a19e is refused at B350/P0x4c, 589 processed instructions, an 8-byte write at fp-536. Its entire frame reaches fp-560. It differs from the retained fdadfcf6a6 B and was claimed, loaded once in a 16 GiB Spark guest, and durably indexed. Verification source: c65d03ba6587a59916d4e33853e8757c12664b10. The combined candidate's first refusal is a compiler spill of the preceding helper result, corresponding to original physical cell 458, split cell 527, packed cell 527 and LLVM physical slot 64. The adjacent native instruction is ldur w23, [x22, #63]; the spilled r0 value stays full width.

The measured lifetime graph has 309 private cells and 53 cells proved u32 by their local definitions. Narrowing followed by the existing word coloring keeps a 560-byte frame. The private-cell dead-store analysis removes zero stores; these diagnostic MIRs were not loaded. Byte occupancy lowers the frame to 516 bytes, a 44-byte reduction. Three address-taken objects consume 40 bytes. One 4-byte cell remains below fp-512: original cell 622, LLVM physical slot 62 at fp-516. Its defining value is r9 & 15, attached to native P0x620 (str x30, [sp, #80]). The two zero-path clones retain that cell's defining writes. Full state, direct-access lifetime scope, provenance rows, slot mapping and diagnostic measurements remain under /workspaces/kprog-raw/atetframe100 and in this receipt.

The half-storage B has an indexed refused verdict. refused	B221951	R2 pointer += pointer prohibited	processed=1441	stack=512
Disposition: candidate saved and task worktree dropped.
The load drivers stop at bsame same, claim retained (0) and busy (3); reserved (1) permits the one load. Generation alone has the 6 GiB process limit. Guest loads are outside it. The earlier fdadfcf6a6 refusal, this combined refusal, and each new verdict remain attached to their own B and source commits.

| Application / named scope | Accepted before | Accepted after |
| --- | --- | --- |
| Tetragon, post-BZEDvA | 0/1 | 0/1 at landed source |
| BCC, Cilium, Katran, OTel, Tracee | No named requests | No named requests |

The other fifteen requests keep their recorded verdicts without generation or reload. These are task counts, not an application census.

Recorded process IDs: {"finalizer": "510175", "generate": "502460", "mir-capture": "502461", "pipeline": "508864", "server": "508965"}. Both first-verdict sequences have completed and no task background job remains. Outputs: /workspaces/kprog-raw/atetframe100/half/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/gen.json, comparison.txt, claim.rc/claim.json, load-results.json, vlog.txt, pipeline-state.json and pipeline.done. The completed finalizer saved/dropped the task worktree and committed the first-verdict receipt. Restored source b1cfe5f6f7437dbca114c94f83b2a50a9cd14b26 matches the eleven candidate production/test paths and is saved with the candidate chain. Candidate objects and logs remain on persistent storage; saved source commits remain in the repository object store and worktrees-saved.

Exact next step: Restore the saved de40d05273 candidate (equivalent restoration b1cfe5f6f7) in a bounded task worktree and inspect R2 += R1 at B221951, native P0x444, bpf_tail_call(), generated-source line 3805. Trace both operands through the preserved full-width cells and the new half-word cells. Retain a genuine source type error as a semantic refusal; repair only a demonstrated lowering mismatch. Generate only post-BZEDvA after that repair, compare against the retained half-storage B, and follow claim/add for its first verdict. Land on an acceptance, then continue the other fifteen requests without retained acceptance. The measured 516-byte frame and residual cell 622 (r9 & 15 at native P0x620) are separate remaining frame evidence.

Landing blocker: post-BZEDvA has no gained acceptance; the first indexed refusal is R2 pointer += pointer prohibited at B221951/native P0x444, with a separately measured 516-byte physical frame.
