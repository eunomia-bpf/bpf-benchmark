# Producer scalar shared tag-word migration

Proof commit: 4c144cfbd08b0305ece89b866ad9c26c46278193.

Eight proof modules, +56/-24; runtime production +0/-0. Scalar source cuts are derived from the actual post-GPR sequence instead of stale numbered AST names. Base/scalar/return store rows use the current nineteen-local layout; ghost framing uses seven objects. The complete original eight provider/store sites retain traces, typed readbacks, caller and context frames. The shared tag-word Mint64 zero read is derived through the same scalar execution. Added noncomputable sections match imported AST declarations. No theorem premise or axiom is added.

Eight source builds pass; 19 fresh public theorem axiom queries pass. No sorryAx, Lean.ofReduceBool or new axiom. CPUs 16-19, two threads, 8 GiB guard; no cutoff.

| Module | Seconds | Peak PSS KiB |
| --- | ---: | ---: |
| X86ProducerScalarSource | 3.19 | 1,813,923 |
| X86ProducerScalarStore | 2.55 | 1,799,943 |
| X86ProducerScalarValue | 2.53 | 1,798,929 |
| X86ProducerScalarExecute | 22.35 | 4,669,500 |
| X86ProducerScalarStage | 2.33 | 1,795,717 |
| X86ProducerScalarChain | 3.20 | 1,862,812 |
| X86ProducerScalarInitialize | 2.85 | 1,843,409 |
| X86ProducerScalarPrefix | 6.38 | 1,944,032 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.

Eight scalar modules build from current source; nineteen public theorem axiom queries use these fresh artifacts. Other imports use retained predecessor artifacts. The full dependency scan, including the 353 modules blocked in the earlier scan, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD stays at its imported boundary.

Start at KProgFormal/ClightRefinement/X86ProducerStackBaseSource.lean and X86ProducerStackBasePrefix.lean, the next scalar-prefix importer. Migrate their old local/ghost contracts and preserve the scalar-prefix shared-word output through return-zero and the kind1 source call. Continue through the downstream source proofs, then the full dependency scan and the 1,317-query suite. Use this receipt run.py with /var/tmp/kprog-tmp/formal48/lean; retained imports link to formal47. Unlink only each target olean symlink before rebuilding that module from source.

No external blocker. The completed step ends here; downstream source migration continues next.
