# Shared tag-word release return proofs

Both return paths pass the actual final helper nonvolatile-target premise to the complete release proofs. The general return path carries explicit tag/cache separation. The cache-preserving path uses its existing Outside contract. All original return, free, architectural observation and cache frame conclusions remain.

Proof commit: 53ae13043ad37f288a5894579ddb7a9474d6ebba. Production +0/-0; library proof +12/-6.

Both changed modules and seven prerequisite modules compile from current source. Forty-two closure queries (41 unique theorems) pass without sorryAx or Lean.ofReduceBool. Existing CC.externalFunctionsSem and CC.inlineAssemblySem remain explicit in the closures. CPUs 16-19, one compiler, retained 8 GiB guard.

| Module | Seconds | Peak PSS KiB |
| --- | ---: | ---: |
| X86ReleaseReturn | 1.04 | 1,787,010 |
| X86ReleaseReturnCacheFrame | 1.03 | 1,790,364 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Full dependency compilation and the retained 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.

Compilation used a task worktree artifact overlay. The first compile records a missing dependency in the initially empty overlay. The second uses links to existing dependencies, replacing each of nine target objects with a newly compiled local file. All attempts, source hashes, patches and closure output are retained. The first landing raced a concurrent shared receipt commit; the second landed and removed the worktree. No source conflict occurred.

Migrate the producer View constructors in X86ProducerHeaderViews.lean and X86ProducerHeaderComplete.lean to binding+64, actual pointerOffset slots, Mint64 rights and initialized numeric shared tag-word readbacks. Thread Nonvolatile through callers of X86ReleaseReturn.execute/from_load and X86ReleaseReturnCacheFrame.execute/from_load; the general return API also needs tagSeparate, derivable from an existing Outside premise when available. Then apply the remaining 39 formal16 drafts with per-file applicability checks and run the full dependency scan and retained 1,317-query suite. Start from coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json. Pointer-valued unsigned-long ADD remains at its imported boundary.

No external blocker. No task-owned compiler remains active.
