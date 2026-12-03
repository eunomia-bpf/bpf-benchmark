# Producer header target address migration

X86ProducerHeaderAddress and X86ProducerHeaderTarget now prove the actual target addresses for all 19 producer-header assignments. The six inline-value records have stride eight with their pointer at offset zero. Row 8 stores the shared tag-word pointer at header offset 64; rows 9..18 occupy offsets 72..144. The proof retains actual Clight lvalue evaluation and imported composite-layout premises. Cached member definitions are explicitly noncomputable, matching the exported identifiers.

Proof commit: 7b7d0be3640204db28009954953cb01f2e05dde4. Production +0/-0; library proof +41/-42.

Two modules compile from current source. Five public closure queries depend only on propext, Classical.choice and Quot.sound; sorryAx and Lean.ofReduceBool are absent. One compiler, CPUs 16-19, 8 GiB PSS guard; no cutoff.

| Module | Result | Seconds | Peak PSS KiB |
| --- | --- | ---: | ---: |
| X86ProducerHeaderAddress | pass | 4.13 | 1,854,288 |
| X86ProducerHeaderTarget | pass | 2.86 | 1,827,643 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Full dependency compilation and the retained 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.

Current-source compilation used a complete artifact overlay from formal30 with both target objects replaced by newly compiled objects. Source hashes, source patches, commands, memory and duration records are retained. The first compilation stopped at cached member definitions requiring noncomputable; the corrected definitions compile. No task-owned compiler remains active.

Per the task prompt, this proof-only step was edited in the shared formal tree and committed with the private-index helper. Focused diff review confirmed proof-only scope, retained source expressions and layout premises, and a net reduction of one proof line.

Start with kprog/formal/KProgFormal/ClightRefinement/X86ProducerHeaderRhs.lean. Migrate Fin 24 to Fin 19 and prove row 8 via actual array decay of the volatile unsigned-long tag-word array; retain the existing row 0 GPR array-field case and address-of cases for other rows. Adapt cast_pointer to the same 19 source expressions. Then migrate HeaderStore/Initialize, HeaderViews/HeaderComplete and derive the initialized numeric shared-word read from the preceding volatile source store. Continue the retained formal16 downstream drafts, full dependency scan and 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.

No external blocker. The next proof step is the header RHS migration.
