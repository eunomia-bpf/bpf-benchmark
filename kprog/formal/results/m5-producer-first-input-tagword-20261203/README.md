# Producer first-input shared tag word

X86ProducerFirstInputPrefix.from_call now composes the initial imported Clight Step2 closure with the five actual first-input entry transitions. The same execution preserves the derived zero-valued shared tag-word read for every allocated row-eight SourceLocal, together with ABI/ghost readbacks, current context inputs, caller FrameBelow, permissions and allocation frontier. X86ProducerFirstInput uses a noncomputable section for source-dependent definitions.

Proof commit: b1ab0beb3438a4ccab98dfa89c0474c8b3b94436. Production +0/-0; library proof +12/-7.

Proof review: two library modules, +12/-7; production +0/-0. The first-input entry remains its existing five-step InternalRun, composed through its sound closure. The shared-word observation is passed directly from the initialized prefix on the same unchanged heap. No initialized-memory premise, provider-outcome premise or axiom is added. Imported closure assumptions remain propext, Classical.choice, Quot.sound, CC.externalFunctionsSem and CC.inlineAssemblySem.

Twenty-seven public axiom queries pass without sorryAx or Lean.ofReduceBool. No new axiom.

| Module | Result | Seconds | Peak PSS KiB |
| --- | --- | ---: | ---: |
| X86ProducerFirstInput | pass | 90.34 | 4,675,866 |
| X86ProducerFirstInputPrefix | pass | 2.93 | 1,790,940 |

One compiler at a time on CPUs 16-19, two Lean threads, under the inherited 8 GiB guard; no cutoff.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.

This completes the first-input-prefix migration step. The full dependency scan, including the 353 previously blocked modules, and the retained 1,317-query suite remain pending. The 24 inherited closure queries use retained downstream HeaderComplete artifacts; three queries cover the freshly rebuilt first-input binding, entry and prefix. These focused builds do not establish that downstream sources compile. Pointer-valued unsigned-long ADD remains at its imported boundary.

Start from kprog/formal/KProgFormal/ClightRefinement/X86ProducerRaxPrefix.lean and its X86ProducerRaxReturn.lean / X86ProducerGprStore.lean prerequisite proofs, then X86ProducerGprPrefix.lean. Rebuild their dependency chain against /var/tmp/kprog-tmp/formal41/lean using this receipt run.py LEAN_PATH. Migrate the RAX/GPR consumers to the shared-tagword layout: consume the added tagWord tuple member, compose the prefix closure directly instead of prefixRun.sound, use Fin 7 ghost names and Fin 19 source rows, and derive/preserve the actual shared-word reads and writes through provider Outcome.frame and store frames. Carry these observations through the later setup prefixes into HeaderViews/HeaderComplete. Then migrate remaining retained drafts, run the full dependency scan and the 1,317-query suite.

No external blocker. The next proof dependency is the RAX/GPR consumer of the migrated first-input prefix.
