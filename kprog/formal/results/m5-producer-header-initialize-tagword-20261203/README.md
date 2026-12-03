# Producer header initialization migration

X86ProducerHeaderInitialize now composes all 19 actual header-pointer assignments into 57 internal source transitions. The proof retains exact pointer readback for every row, other-block loads, frame, access and allocation-frontier conclusions.

Proof commit: a8c2fe635c55f494b679b134572c5abc79db359a. Production +0/-0; library proof +7/-7.

Initialize compiles from current source. Eight public closure queries exclude sorryAx and Lean.ofReduceBool. The initialization and store theorems retain the existing CC.externalFunctionsSem and CC.inlineAssemblySem semantic parameters, together with propext, Classical.choice and Quot.sound. No new axiom is declared.

| Module | Result | Seconds | Peak PSS KiB |
| --- | --- | ---: | ---: |
| X86ProducerHeaderInitialize | pass | 2.00 | 1,793,210 |

One compiler, CPUs 16-19, 8 GiB PSS guard; no cutoff. The formal33 prerequisite artifact overlay was reused with Initialize freshly compiled. Source hashes, patches, commands and logs are retained.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Full dependency compilation and the 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.

Focused diff review: seven lines replaced; existing source evaluations, memory ownership and frame premises retained; zero new declarations. The task prompt specifies the shared formal tree and private-index helper for this proof-only step.

Migrate kprog/formal/KProgFormal/ClightRefinement/X86ProducerHeaderViews.lean to the shared word at source row 8 and six pointer rows 2 through 7, using X86ProducerHeaderInitialize.header_initialized from this step; derive initialized numeric shared-word reads from the preceding volatile source store. Then migrate X86ProducerHeaderComplete.lean, continue the retained formal16 downstream drafts, run the full dependency scan and the 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.

No external blocker. The next proof step is HeaderViews.
