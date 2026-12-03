# Shared tag-word producer allocation proof

X86ProducerCacheAllocation.owned now allocates the actual shared volatile tag-word array and six volatile pointer locals. All six tag places use one allocated block at offset zero. The proof retains original cache permissions, ownership, block separation and lifetime. Noncomputable definitions follow the imported producer declarations. Production source is unchanged.

Proof commit: e06492dec0cb44c3bc581aa007588af2bf3fbecf. Production +0/-0; library proof +16/-20.

Four modules compile from current source, and 27 closure queries pass without sorryAx or Lean.ofReduceBool. The allocation theorem depends only on propext, Classical.choice and Quot.sound. Existing external-function and inline-assembly semantic axioms remain visible in clearing queries. One compiler, CPUs 16-19, 8 GiB PSS guard; no cutoff.

| Module | Result | Seconds | Peak PSS KiB |
| --- | --- | ---: | ---: |
| X86CallFrameClearWord | pass | 3.60 | 1,855,037 |
| X86CallFrameClear | pass | 1.02 | 1,750,011 |
| X86CallFrameComplete | pass | 1.29 | 1,810,351 |
| X86ProducerCacheAllocation | pass | 2.95 | 2,145,765 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits, not compiled closure coverage. The generic allocation module was already present in the inventory. Full dependency compilation and the retained 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.

Current-source compilation used a complete artifact overlay with all four target objects replaced by the newly compiled objects. Other prerequisite objects came from the shared build cache. The initial incomplete-overlay import error and its corrected run are retained. No task-owned compiler remains active. Source hashes and patches are retained with every command.

Per the task prompt, this proof-only step was edited in the shared formal tree and committed with the private-index helper; no generator worktree or production change was needed.

Migrate kprog/formal/KProgFormal/ClightRefinement/X86ProducerHeaderSource.lean against the actual producer in Clight/X86ProgramProfileParts/Part031.lean. Replace the six removed tag identifiers with the single ___x86_stack_value_tagw array of one volatile unsigned long and six volatile pointer locals. Relocate the header cut before _cells: the old _30 suffix starts at binding._tagw after _cells. Enumerate the actual header assignments, types and offsets, then propagate through HeaderLocals/Target/Rhs/Store/Initialize and HeaderViews/HeaderComplete. Derive the initialized numeric shared-word read from the preceding source store. Continue the retained formal16 drafts, full dependency scan and 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.

No external blocker. The remaining producer header and downstream migrations are proof work.
