# Producer header store migration

X86ProducerHeaderStore now proves all 19 actual header-pointer assignments with the 184-byte binding record and the shared volatile tag-word pointer type. Each assignment retains its three source transitions, exact readback, neighboring slots, other blocks, permissions, frontier and frame conclusions.

Proof commit: be6e661f513401e1f395661cb169191fe0778475. Production +0/-0; library proof +6/-6.

Store compiles from current source. Seven public closure queries exclude sorryAx and Lean.ofReduceBool. The write theorem uses the existing CC.externalFunctionsSem and CC.inlineAssemblySem semantic parameters in addition to propext, Classical.choice and Quot.sound; no new axiom is declared. The other six queries depend on propext, Classical.choice and Quot.sound.

| Module | Result | Seconds | Peak PSS KiB |
| --- | --- | ---: | ---: |
| X86ProducerHeaderStore | pass | 1.66 | 1,797,012 |

One compiler, CPUs 16-19, 8 GiB PSS guard; no cutoff. The formal32 prerequisite artifact overlay was reused with Store freshly compiled. Source hashes, patches, commands and logs are retained.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Full dependency compilation and the 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.

Focused diff review: six lines replaced; existing source evaluations, memory ownership and frame premises retained; zero new declarations. Per the task prompt, this proof-only step was edited in the shared formal tree and committed through the private-index helper.

Migrate kprog/formal/KProgFormal/ClightRefinement/X86ProducerHeaderInitialize.lean: replace the 24 source rows with 19 and prove the resulting 57 internal transitions, using X86ProducerHeaderStore.write from this step. Then migrate X86ProducerHeaderViews.lean and X86ProducerHeaderComplete.lean to the shared word at source row 8 and six pointer rows 2 through 7; derive initialized numeric shared-word reads from the preceding volatile source store. Continue the retained formal16 downstream drafts, full dependency scan and 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.

No external blocker. The next proof step is HeaderInitialize.
