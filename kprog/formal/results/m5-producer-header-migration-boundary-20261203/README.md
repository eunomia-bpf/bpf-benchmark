# Producer header migration boundary

The producer migration starts before the two View constructors: current-source compilation rejects both allocation and header-source modules. Both reference six removed ___x86_stack_value_tag_N identifiers. The actual producer declares one ___x86_stack_value_tagw array of one volatile unsigned long and six volatile pointer locals. The imported _30 source suffix begins with binding._tagw initialization; its old forward search for _cells therefore fails. Noncomputable annotations and original source/header identities also require migration. No proof interface or production source was changed in this diagnosis step.

Source commit: cb88fe4f43dc30d996b0419ea932db9c208223c5. Production +0/-0; library proof +0/-0.

Three clearing modules compile from current source; two producer prerequisites fail with retained diagnostics. Twenty-six closure queries pass without sorryAx or Lean.ofReduceBool. Existing CC.externalFunctionsSem and CC.inlineAssemblySem remain explicit. CPUs 16-19, one compiler, 8 GiB guard; no memory cutoff.

| Module | Result | Seconds | Peak PSS KiB |
| --- | --- | ---: | ---: |
| X86CallFrameClearWord | pass | 3.50 | 1,852,238 |
| X86CallFrameClear | pass | 1.05 | 1,749,227 |
| X86CallFrameComplete | pass | 1.44 | 1,812,427 |
| X86ProducerHeaderSource | fail | 1.19 | 1,800,156 |
| X86ProducerCacheAllocation | fail | 2.76 | 2,101,512 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits, not compiled closure coverage. Full dependency compilation and the retained 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.

An artifact overlay supplied prerequisite objects, with the five target objects removed before each current-source compilation. The unchanged task worktree was dropped after completion; no task-owned compiler remains active. Source hashes, empty source patches, all diagnostics, closure output and actual imported producer excerpts are retained.

Start with X86ProducerCacheAllocation.lean: use the actual single ___x86_stack_value_tagw array of one volatile unsigned long for every tag place, and the six actual volatile pointer locals for pointer places. Then migrate X86ProducerHeaderSource.lean against Clight/X86ProgramProfileParts/Part031.lean: relocate the actual header cut, enumerate actual assignments and types, and derive actual field offsets. The current _30 suffix begins at binding._tagw, so it cannot locate the earlier _cells assignment. Propagate the new source interface through HeaderLocals/Target/Rhs/Store/Initialize before constructing HeaderViews and HeaderComplete; derive initialized numeric tag-word reads from the real preceding store rather than rights alone. Then propagate Nonvolatile and tag/cache separation through remaining release callers, apply applicable formal16 drafts, run the full dependency scan and retained 1,317-query suite. Pointer-valued unsigned-long ADD remains at its imported boundary.

Files to start from: kprog/formal/KProgFormal/ClightRefinement/X86ProducerCacheAllocation.lean, X86ProducerHeaderSource.lean, and kprog/formal/KProgFormal/Clight/X86ProgramProfileParts/Part031.lean. Related retained migration drafts and full-scan drivers remain under coordinator/cx/formal16/.

No external blocker. The producer prerequisite migrations remain the next proof step.
