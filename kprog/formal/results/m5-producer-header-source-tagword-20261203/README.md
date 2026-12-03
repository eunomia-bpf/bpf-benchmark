# Producer header source and local allocation migration

X86ProducerHeaderSource now enumerates all 19 actual pointer assignments in source order, with six volatile pointer locals and one volatile unsigned-long tag-word array. The cut starts at the Part031 _31 suffix before the _cells assignment. Kernel-checked source_prefix/source_header establish the exact exported statement sequence. X86ProducerHeaderLocals proves allocation, declared-range ownership and source/header separation for every source object.

Proof commit: edff519a92699704899d9203e787ed9eec140c0e. Production +0/-0; library proof +35/-36.

Two modules compile from current source. Five public closure queries depend only on propext, Classical.choice and Quot.sound; sorryAx and Lean.ofReduceBool are absent. One compiler, CPUs 16-19, 8 GiB PSS guard; no cutoff.

| Module | Result | Seconds | Peak PSS KiB |
| --- | --- | ---: | ---: |
| X86ProducerHeaderSource | pass | 1.68 | 1,834,895 |
| X86ProducerHeaderLocals | pass | 2.85 | 2,240,679 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits, not compiled closure coverage. Generic proof modules retain their existing theorem inventory. Full dependency compilation and the retained 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.

Current-source compilation used a complete artifact overlay from formal29 with both target objects replaced by newly compiled objects. No task-owned compiler remains active. Source hashes, source patches, exact commands, memory and duration records are retained.

Per the task prompt, this proof-only step was edited in the shared formal tree and committed with the private-index helper.

Start with kprog/formal/KProgFormal/ClightRefinement/X86ProducerHeaderAddress.lean and X86ProducerHeaderTarget.lean. Migrate Fin 24 to Fin 19: pointer rows 2..7 use values at offset 16 with stride 8 and pointer field offset 0; row 8 is the shared tag-word pointer at offset 64; rows 9..18 occupy offsets 72..144. Replace the old value-record size 16/alignment proof with size 8 and alignment 8. Continue HeaderRhs (row 8 uses array decay), HeaderStore/Initialize, HeaderViews/HeaderComplete. Derive the initialized numeric shared-word read from the preceding volatile source store. Then migrate the retained formal16 downstream drafts, run the full dependency scan and retained 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.

No external blocker. The next proof step is the header-address and RHS migration.
