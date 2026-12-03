# Producer header views migration

X86ProducerHeaderViews now uses the actual 19 source rows and 57 transitions, shared tag-word row 8 at header offset 64, and six pointer rows 2 through 7. Allocation derives writable 64-bit rights, separation and lifetime; the header stores preserve the numeric tag-word read and all existing frame/readback conclusions.

Proof commit: 0b1a0aeccec81c89ee66b09fa0c2299d80b33226. Production +0/-0; library proof +37/-25.

The numeric shared-word read is an explicit new source-cut premise in both exported view theorems. Their start memory is arbitrary except for access equality, so those 19 header-pointer stores cannot establish initialized numeric data. This step proves preservation of that read. Its derivation from the earlier volatile initializer and composition through the intervening prefix remain open. No whole-producer initialization theorem is claimed.

HeaderViews compiles from current source. Ten public closure queries exclude sorryAx and Lean.ofReduceBool. The theorems retain the existing CC.externalFunctionsSem and CC.inlineAssemblySem semantic parameters, together with propext, Classical.choice and Quot.sound. No new axiom is declared.

| Module | Result | Seconds | Peak PSS KiB |
| --- | --- | ---: | ---: |
| X86ProducerHeaderViews | pass | 3.02 | 1,893,264 |

One compiler, CPUs 16-19, 8 GiB PSS guard; no cutoff. The formal34 prerequisite artifact overlay was reused with HeaderViews freshly compiled. The first compile diagnosed a numeric-offset rewrite; the final compile passed. Source hashes, patches, commands and logs are retained.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Full dependency compilation and the 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.

Focused diff review: one proof module, no new declarations; cache/ghost permissions, source/header separation, lifetime, frame and all header-pointer readbacks retained. The task prompt specifies the shared formal tree and private-index helper for this proof-only step.

Start at kprog/formal/KProgFormal/ClightRefinement/X86ProducerHeaderComplete.lean: migrate Fin 24 to the actual Fin 19 source rows and the 72-transition header component to 57, pass the explicit tagWord source-cut premise into initialized_views_with_reads, preserve View.words across context stores using source/header separation, and use X86CallFrameClearWord.pointerOffset for the six pointer rows. Then derive this tagWord premise from the actual preceding volatile initializer by migrating X86ProducerGhostSource.lean, X86ProducerGhostStore.lean and X86ProducerGhostInitialize.lean and carrying its read across the provider/setup prefix. Continue downstream drafts, full dependency scan and the retained 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.

No external blocker. The remaining boundary is the initialization-prefix proof, followed by downstream compilation.
