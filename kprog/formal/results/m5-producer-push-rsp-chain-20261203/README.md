# PUSH RSP proof-chain migration

Proof commit: e85be018dd60610869d93aeb6c62ab66363dc835. Baseline: 7abe4729e982175b5371556b0655e9123a56a4f3.

Six providers compile from current source: X86ProducerPushRspRead, X86ProducerPushRspStore, X86ProducerPushRspValue, X86ProducerPushRspExecute, X86ProducerPushRspResources, X86ProducerPushRspPrefix. RSP temporary identifiers follow current exported source 254/255/256. Seven source-dependent definitions are noncomputable. Store permissions use the current 19 source locals. The post-store ghost View now preserves its shared numeric tag-word read using the actual separation of source local 8 and GPR local 0. Existing byte 64 RSP and byte 72 scalar-tag observations remain proved. The diff is +25/-17 proof lines across six files, with zero runtime production lines changed.

All ten public theorem type/axiom query pairs pass. Their closures contain neither sorryAx nor Lean.ofReduceBool. Existing imported semantic boundaries, including pointer-valued unsigned-long ADD, remain at their imported boundary.

Every invocation uses CPUs 16-19 and -j2 with the inherited 8 GiB summed-PSS guard. No memory cutoff occurred. All attempts, commands, source hashes and start patches are retained. The first closure attempt records the missing resource artifact while that provider was still being migrated; public-closure-current checks all six completed artifacts.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
| X86ProducerPushRspExecute-updated | 0 | 1.17 | 1808209 |
| X86ProducerPushRspPrefix-current | 0 | 1.24 | 1808890 |
| X86ProducerPushRspRead-migrated | 0 | 1.24 | 1804156 |
| X86ProducerPushRspRead-original | 1 | 2.10 | 1817153 |
| X86ProducerPushRspResources-current | 0 | 1.30 | 1791842 |
| X86ProducerPushRspResources-framed-word | 1 | 3.14 | 1810969 |
| X86ProducerPushRspResources-separated-word | 1 | 1.27 | 1797491 |
| X86ProducerPushRspResources-shared-word | 1 | 1.24 | 1800627 |
| X86ProducerPushRspResources-updated | 1 | 1.16 | 1752481 |
| X86ProducerPushRspStore-migrated | 1 | 9.63 | 2012742 |
| X86ProducerPushRspStore-updated | 0 | 1.17 | 1803097 |
| X86ProducerPushRspValue-updated | 0 | 1.19 | 1805526 |
| public-closure-current | 0 | 1.24 | 1768628 |
| public-closure | 1 | 0.54 | 517959 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts inventory application-named ClightRefinement source modules and theorem/lemma declarations, including private/protected declarations. counts.json compares committed source blobs and recomputes declarations. These counts are independent of dependency-build coverage. Six current-source provider compilations completed this step. The full dependency scan and 1,317-query suite remain pending; 353 blocked modules is the previous full-scan observation. Zero verifier loads and zero timing runs were performed. kprog/verify remains at tree 4bab618b8750593eaf1f2ca06a03853834558849.

## Exact next step

Compile and migrate kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushStackSource.lean against the completed RSP prefix, then continue provider order through PushStorageSource, PushMetadataSource, PushPointerRead, PushStackSetup and the rest of the PUSH chain. Provider ordering is retained at kprog/formal/results/m5-producer-push-read-chain-20261203/provider-order.json. Then continue HeaderReady/SubResources and SubAllocated/SubReadSite before the formal16 dependency scan and PublicQueries-final-source2.lean.

Start from this receipt's run.py, setup-overlay.py, compile.sh, source.patch and /var/tmp/kprog-tmp/formal63/lean. For a new task prepend its new overlay before formal63 in run.py and change setup-overlay.py's old path to formal63. Unlink only each module's individual output symlink before compiling it. Retained dependency artifacts supply imports; they do not establish current-source compilation of their modules.

No external blocker. Remaining work is downstream proof migration, full dependency compilation and the complete public closure suite. This session ends after the six-provider RSP step.
