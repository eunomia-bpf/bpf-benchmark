# Producer GPR prefix shared tag-word migration

Proof commit: 9d201c6e9a0c85c05f9f882259eb8a217e1d150a.

Seven proof modules, +41/-14; runtime production +0/-0. All sixteen source tag assignments retain the original Sloop/Sbreak wrapper. Constructed value/tag pairs take eight internal transitions; the real RSP branch takes thirteen. The GPR prefix consumes the current seven-ghost/nineteen-local contract, composes the entry Star directly, and frames the shared-word Mint64 zero read through actual provider/GPR effects. No premise or axiom is added. Added noncomputable sections match the imported AST. No test boilerplate, runtime behavior, default, architecture or public prose changes.

Seven source builds pass; 18 fresh public theorem axiom queries pass. No sorryAx, Lean.ofReduceBool or new axiom. CPUs 16-19, two threads, 8 GiB guard; no cutoff.

| Module | Seconds | Peak PSS KiB |
| --- | ---: | ---: |
| X86ProducerGprSites | 3.25 | 1,814,624 |
| X86ProducerGprEnter | 23.21 | 4,662,862 |
| X86ProducerGprPair | 2.40 | 1,798,845 |
| X86ProducerGprExecute | 2.57 | 1,794,819 |
| X86ProducerGprStage | 2.24 | 1,816,266 |
| X86ProducerGprChain | 2.87 | 1,815,018 |
| X86ProducerGprPrefix | 3.42 | 1,891,569 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.

Seven GPR modules build from current source; eighteen public theorem axiom queries use these fresh artifacts. Other imports use retained predecessor artifacts. The full dependency scan, including the 353 modules blocked in the earlier scan, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD stays at its imported boundary.

Start at KProgFormal/ClightRefinement/X86ProducerScalarSource.lean, the direct importer of X86ProducerGprPrefix, and its ScalarStore/ScalarExecute/ScalarStage/ScalarChain/ScalarInitialize/ScalarPrefix dependents. Its retained eight-site/Fin-24 source contract needs migration against the current AST and nineteen locals. Use this receipt run.py with /var/tmp/kprog-tmp/formal47/lean, whose retained imports link to formal46. Unlink only each target olean symlink before rebuilding that module from source. Thread the GPR-prefix shared-word output through the downstream contracts. Then run the full dependency scan and the 1,317-query suite.

No external blocker. The completed step ends here; downstream source migration continues next.
