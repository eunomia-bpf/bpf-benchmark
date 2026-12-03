# Shared tag-word complete release proofs

X86ReleaseOuterComplete and X86ReleaseOuterCacheFrame compose the actual final frame-helper CC.Star result. Their interfaces carry nonvolatile target premises. Shared tag-word numeric readbacks survive each cache write using explicit tag/cache separation; the cache-preserving proof derives it from its existing Outside footprint. Both byte-completion statements name the actual byte source arm, applying two retained formal16 drafts.

Proof commit: 792c091f2220e165d30f2555007b3b0f238626f2. Production +0/-0; library proof +55/-32.

All four changed modules compile. Thirty-six closure queries (35 unique theorems) pass without sorryAx or Lean.ofReduceBool. Existing CC.externalFunctionsSem and CC.inlineAssemblySem remain in the closures. CPUs 16-19, one compiler, retained 8 GiB guard.

| Module | Seconds | Peak PSS KiB |
| --- | ---: | ---: |
| X86ReleaseByteComplete | 1.23 | 1,781,725 |
| X86ReleaseByteCompleteFrame | 1.19 | 1,784,880 |
| X86ReleaseOuterComplete | 2.54 | 1,845,194 |
| X86ReleaseOuterCacheFrame | 2.67 | 1,844,397 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. The full dependency scan and retained 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.

Compilation used a task worktree artifact overlay. ClearWord, Clear and Complete were compiled from current source first. The first outer compilation records the older byte-completion source-arm mismatch; the second compiled both migrated byte completions before both outer modules. The closure queries used those new local artifacts. All attempts and source patches are retained. The proof commit was landed and the worktree removed. run.py records the former build root for provenance.

Migrate X86ReleaseReturn.lean and X86ReleaseReturnCacheFrame.lean to thread X86CallFrameComplete.Nonvolatile through their calls to the outer all_offsets theorems. X86ReleaseReturn also needs tagSeparate (the shared tag block differs from the cache block); derive it from an existing Outside premise when available. Then migrate the producer View constructors in X86ProducerHeaderViews.lean and X86ProducerHeaderComplete.lean to binding+64, actual pointerOffset slots, Mint64 rights and initialized numeric shared tag-word readbacks. Apply the remaining 39 formal16 drafts with per-file applicability checks, then run the full dependency scan and retained 1,317-query suite. Drafts and scan drivers: coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json. Two byte-completion drafts are landed in this step. Pointer-valued unsigned-long ADD remains at its imported boundary.

No external blocker. No task-owned compiler remains active.
