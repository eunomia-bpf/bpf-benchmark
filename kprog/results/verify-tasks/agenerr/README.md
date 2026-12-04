# Tracee arm64 frontend generation errors

Completed 2026-12-04T11:52:35.826015+00:00.

Three named requests had frontend generation errors at the reference census source dbab1b11742c1bbe2c18c86433da1383269231f1. All three reproduced at 22cf23138c5e5e3b03a2864ef2ef83baa571bf84 under a 6 GiB virtual-memory allowance. LLVM 18 reports `LLVM ERROR: out of memory` in `PromoteMemToReg` called by `SROAPass::run`, during frontend O2 optimization.

| Request | Native entry | Linked instructions | Backward branches | Native frame bytes |
|---|---|---:|---:|---:|
| post-BYpc61 | trace_ret_vfs_write_tail | 5177 | 200 | 272 |
| post-JKA8lH | trace_ret_kernel_write_tail | 5177 | 200 | 272 |
| post-xKDiTz | trace_ret_vfs_writev_tail | 5201 | 201 | 288 |

The construct is each linked write-tail instruction body with simulator register/stack state flowing through its control-flow graph. The C frontend completed with LLVM optimization disabled; the failure is LLVM scalar promotion, rather than C parsing or a checker verdict. These frame sizes describe P's generated representation; verdicts.tsv separately records checker stack statistics.

Candidate a544133bc940f56df7f8328b1dd4d854f90d2891 changes only kprog/arm64/trusted_specializer.py (+14/-7 production lines; zero test lines). It emits frontend IR, runs standard LLVM SimplifyCFG, then the standard O2 pipeline. The single-request diagnostic completed frontend optimization with peak RSS 4742960 KiB. The three-request generation completed in 315.750 seconds: generated 3, errors 0. Source association is retained in evidence.tar.gz; generation metadata names the parent plus the exact source diff, and the candidate commit contains that diff.

Each candidate B compared different with bsame.py. Each obtained a first-load claim and was loaded exactly once on the existing Spark arm64 KVM path. The two batches contain 2 and 1 requests. Verification utility source: 508fd438b146880fc4b7de0b44b8087745cb7257. The guest image and verify-b digests were checked against the census identities. All three observations were durably added to the shared verdict index.

The checker refused all three at processed instruction count 16777217. post-BYpc61 and post-JKA8lH stop at B86032; post-xKDiTz stops at B74297. The named acceptance count is 0/3 -> 0/3; generation is 0/3 -> 3/3. The refusals remain recorded with their B and source. No accepted B was generated or loaded.

No acceptance gain was obtained, so the candidate was saved and the task worktree dropped. The saved patch is /workspaces/kprog-raw/worktrees-saved/kprog-agenerr-20261204T115119Z. No production change landed. counts.tsv preserves the reference census application counts from kprog/results/verify-census-arm64/20261204T091305Z-refresh/; these are reference counts, not a new census.

Raw data: /workspaces/kprog-raw/agenerr. evidence.tar.gz contains causes, construct summaries, source association, generation records, object comparisons, claims/add receipts, input hashes and all three checker logs. Experiments also record label compaction (frontend SROA allocation failure) and a local-debug-metadata candidate stopped after the CFG-order candidate completed. The generation, driver and guest workers have finished; the transfer server was stopped. Compiler scratch was removed.
