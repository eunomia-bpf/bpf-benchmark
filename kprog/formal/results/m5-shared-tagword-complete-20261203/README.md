# Complete shared tag-word call-frame clearing

X86CallFrameComplete now composes all six original guarded clearing stages, helper entry and return, and caller restoration using CC.Star over CC.Step2. View reads the shared tag-word pointer at binding+64 and each real pointerOffset. Mint64 writable rights and numeric word readbacks survive each stage. Equality of the shared header read derives equality of all tag locations. Nonvolatile premises expose the ordinary-memory branch of the volatile builtins. Permissions, nextblock, ready temporaries and outside-target memory framing are retained.

Proof commit: 74bb39486b726de3d062f3b92d6c192fef1ee17a. Production +0/-0; library proof +67/-53.

The migrated module compiles in 1.32 seconds with peak PSS 1,810,286 KiB. Twenty-six closure queries (25 unique theorems), including body, call, from_site and after_last, pass without sorryAx or Lean.ofReduceBool. Existing CC.externalFunctionsSem and CC.inlineAssemblySem remain in the closures. CPUs 16-19, one compiler, existing 8 GiB guard.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. The full dependency scan and retained 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.

Compilation used an isolated worktree artifact overlay. The initial log records the older shared Clear artifact interface. The second build compiled ClearWord, Clear and Complete in dependency order from current source; the final build and closure queries used those new local artifacts. Every attempt is retained. The worktree was landed and removed. run.py records the former build root for provenance.

Migrate the direct consumers X86ReleaseOuterComplete.lean and X86ReleaseOuterCacheFrame.lean to the new X86CallFrameComplete.Nonvolatile premise and CC.Star results; update the producer/header View constructors for binding+64, Mint64 writable rights and numeric word readbacks. Start from X86CallFrameComplete.lean and X86ProducerHeaderComplete.lean. Then apply the retained 41 formal16 drafts and run the full dependency scan plus 1,317 closure queries. The drafts and scan drivers remain at coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json. Pointer-valued unsigned-long ADD remains at its imported boundary.

No external blocker. No task-owned compiler remains active.
