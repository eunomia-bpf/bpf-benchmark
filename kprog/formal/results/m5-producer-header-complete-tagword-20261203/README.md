# Producer header completion migration

X86ProducerHeaderComplete now composes the actual 19-row header initializer (57 transitions), five context stores (15), and genuine bind loop/first label (7) into 79 internal transitions to the first PUSH call. The two exported theorems use the shared tag-word header at offset 64 and the six pointer offsets from X86CallFrameClearWord.pointerOffset. Context stores preserve View.words through source/header block separation; all cache views, context readbacks, permissions, lifetimes and frames remain proved.

Proof commit: 25e1d6459fcc07612ce700126906dc04e421b98b. Production +0/-0; library proof +25/-17.

The numeric shared-word read remains an explicit tagWord premise at headerStart. This step proves its preservation to firstCall; deriving it from the earlier volatile initializer remains open. No whole-producer initialization theorem is claimed.

HeaderComplete compiles from current source. Twelve public closure queries exclude sorryAx and Lean.ofReduceBool. Existing semantic parameters CC.externalFunctionsSem and CC.inlineAssemblySem remain, together with propext, Classical.choice and Quot.sound. No new axiom is declared.

| Module | Result | Seconds | Peak PSS KiB |
| --- | --- | ---: | ---: |
| X86ProducerHeaderComplete | pass | 2.19 | 1,797,553 |

One compiler on CPUs 16-19 with the inherited 8 GiB PSS guard; no cutoff. The first compile exposed Unicode transport corruption; the corrected transport passed. The formal35 prerequisite artifact overlay was reused and HeaderComplete was freshly compiled. Source hashes, patches, commands and logs are retained.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Full dependency compilation and the 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.

Focused diff review: one proof module, no new declarations, +25/-17 proof lines; all readback, frame, rights and lifetime conclusions remain for the actual rows. The task prompt specifies the shared formal tree and private-index helper.

Start at kprog/formal/KProgFormal/ClightRefinement/X86ProducerGhostSource.lean, X86ProducerGhostStore.lean and X86ProducerGhostInitialize.lean. They still describe twelve alternating byte-tag/null-pointer assignments and Fin 24 rows. Migrate them to the actual shared-word volatile initializer and Fin 19 source locals, derive a numeric Mint64 read for source row 8, and carry it through the provider/setup prefix to supply the explicit tagWord premise of HeaderViews and HeaderComplete. Then migrate downstream compositions, run the full dependency scan and the retained 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.

No external blocker. The initialization-prefix proof and downstream compilation remain.
