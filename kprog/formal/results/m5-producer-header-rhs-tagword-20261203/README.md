# Producer header RHS migration

X86ProducerHeaderRhs now proves the actual RHS evaluations and pointer casts of all 19 original header assignments. Row 8 uses array decay of the original one-element volatile unsigned-long shared tag-word array. The GPR-union field case and other address-of expressions retain their real source evaluations and allocation binding premises.

Proof commit: c90b57db90e86323f9d858f8ee37b59f16748f38. Production +0/-0; library proof +25/-8.

The module compiles from current source. Five public closure queries depend only on propext, Classical.choice and Quot.sound; sorryAx and Lean.ofReduceBool are absent. The queries cover source_header, source_local, source_separate, rhs_pointer and cast_pointer. Public type queries show Fin 19 for both RHS theorems. One compiler, CPUs 16-19, 8 GiB PSS guard; no cutoff.

| Module | Result | Seconds | Peak PSS KiB |
| --- | --- | ---: | ---: |
| X86ProducerHeaderRhs | pass | 4.37 | 1,970,093 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Full dependency compilation and the retained 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.

Current-source compilation used a complete artifact overlay from formal31 with the RHS object replaced by its newly compiled object. Source hashes, source patches, commands, memory and duration records are retained. The focused diff review retained the source-expression and memory premises. The separate array-decay branch accounts for the added proof lines. No task-owned compiler remains active.

Per the task prompt, this proof-only step was edited in the shared formal tree and committed with the private-index helper.

Start with kprog/formal/KProgFormal/ClightRefinement/X86ProducerHeaderStore.lean: migrate Fin 24 to Fin 19, update the actual header-size certificate and pointer-type access cases, and compile its 19 source assignment transitions against the migrated RHS and target proofs. Then migrate X86ProducerHeaderInitialize.lean and the HeaderViews/HeaderComplete consumers; derive the initialized numeric shared-word read from the preceding volatile source store. Continue the retained formal16 downstream drafts, full dependency scan and 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.

No external blocker. The next proof step is the header store migration.
