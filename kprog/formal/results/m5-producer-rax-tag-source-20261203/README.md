# Producer RAX tag source prerequisites

The input-return continuation and GPR layout/address prerequisite modules compile against the migrated first-input overlay. InputReturn and GprLayout mark source-derived definitions noncomputable. GprAddress.source_tag now certifies the real array-cell tag lvalue inside its one-shot loop; arrayTagTarget records that original expression. The named-field address lemmas remain available as layout facts.

Proof commits: b8f2f8fb0f0875de324bb40235137ad299551420, 4f989ce5f610b853c565400c3250edbcb91928ad.

Proof review: three library modules, +20/-1; production +0/-0. Existing four-step input return, GPR offsets and address lemmas are unchanged. The corrected source certificate is checked by kernel equality against the actual export. No premise, successful-store assumption or axiom is added.

37 public axiom queries pass without sorryAx or Lean.ofReduceBool; no new axiom. Ten queries cover freshly rebuilt theorems.

| Module | Result | Seconds | Peak PSS KiB |
| --- | --- | ---: | ---: |
| X86ProducerInputReturn | pass | 52.05 | 1,807,319 |
| X86ProducerGprLayout | pass | 51.84 | 2,733,618 |
| X86ProducerGprAddress | pass | 61.87 | 2,606,497 |

One compiler at a time on CPUs 16-19, two Lean threads, under the inherited 8 GiB guard; no cutoff. Wrapper lock wait is included in elapsed time.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.

This completes the input-return/layout/address prerequisite step and records the RAX tag-store source diagnosis. GprStore, RaxReturn, RaxPrefix and GprPrefix remain uncompiled against the migrated chain. The full dependency scan, including the 353 previously blocked modules, and retained 1,317-query suite remain pending. Twenty-seven queries use inherited artifacts, including retained downstream HeaderComplete; ten queries cover freshly rebuilt prerequisite theorems. These checks do not establish downstream source compilation. Pointer-valued unsigned-long ADD remains at its imported boundary.

Start from KProgFormal/ClightRefinement/X86ProducerGprAddress.lean: prove the address of arrayTagTarget using cells_offset, source_layouts and X86RegisterLayout.tag_offset. Update X86ProducerGprStore.lean to use that actual tag lvalue (and Fin 19 source rows). In X86ProducerRaxReturn.lean compose the real Sloop tag update with its loop entry/break transitions and derive the execution count from that source. Then migrate X86ProducerRaxPrefix.lean and X86ProducerGprPrefix.lean to the added tagWord result, direct prefix Star closure, Fin 7 ghost names and Fin 19 source rows. Preserve row-eight shared-word reads through Outcome.frame and store frames. The pending-rax-consumers.patch retains unvalidated interface drafts; review them before applying. Use this receipt run.py with /var/tmp/kprog-tmp/formal42/lean, which has fresh InputReturn, GprLayout and GprAddress artifacts. Rebuild GprStore/RaxReturn/RaxPrefix rather than using inherited artifacts. Continue the later prefixes and full scan after this chain compiles.

No external blocker. The next proof dependency is the array-tag address/store and one-shot-loop execution.
