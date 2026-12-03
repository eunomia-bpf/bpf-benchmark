# PUSH prefix and RSP address proof migration

Proof commit: f481eee868f599085aab5cca53d02f98653c5fa1. Baseline: b93cfa5e42d92501da60233aa46869d84f845b0a.

All three modules named for this step compile from current source: X86ProducerPushPrefix, X86ProducerPushReadPrefix and X86ProducerPushRspAddress. Nine source-derived definitions receive noncomputable annotations. The address certificate and its read premise now use current source temporary 255; the target certificate uses temporary 254. The current exported expressions are retained in logs/inspect-address-qualified.log. The genuine GPR address remains byte 64.

The diff changes 12 proof lines in each direction across two files. Runtime production changes are zero lines. X86ProducerPushReadPrefix compiles unchanged. All eight public theorem type/axiom query pairs pass, with neither sorryAx nor Lean.ofReduceBool in their closures. Existing imported semantic boundaries, including pointer-valued unsigned-long ADD, are retained.

Each invocation uses CPUs 16-19 and -j2 under the inherited 8 GiB summed-PSS guard; no memory cutoff occurred. The address compilation completes in 18.49 seconds with observed peak PSS 2828988 KiB. Commands, source hashes, source patches and every attempt are retained. The initial inspection used unresolved short names; its corrected qualified-name inspection passes.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
| X86ProducerPushPrefix-after-prefix | 0 | 1.19 | 1801153 |
| X86ProducerPushPrefix-original | 1 | 1.18 | 1798638 |
| X86ProducerPushReadPrefix-after-prefix | 0 | 1.15 | 1749364 |
| X86ProducerPushRspAddress-after-prefix | 1 | 1.18 | 1801012 |
| X86ProducerPushRspAddress-migrated | 0 | 18.49 | 2828988 |
| inspect-address-qualified | 0 | 3.78 | 1767273 |
| inspect-address | 1 | 1.23 | 1805040 |
| public-closure | 0 | 1.19 | 1795192 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

These counts inventory application-named ClightRefinement source modules and theorem/lemma declarations, including private/protected declarations. counts.json compares committed source blobs and recomputes declarations. They are independent of dependency-build coverage. This step compiles three providers. The full dependency scan and 1,317-query suite remain pending; 353 blocked modules is the previous full-scan observation. There were zero verifier loads and zero timing runs. kprog/verify remains at tree 4bab618b8750593eaf1f2ca06a03853834558849.

## Exact next step

Migrate kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushRspRead.lean against X86ProducerPushRspSource.reads and X86ProducerPushRspAddress.current_value. Its firstTemps, secondTemps, temps and lastCell still name temporaries 228/229/230; the current exported source names 254/255/256. Mark its source-dependent temporary-environment definitions noncomputable as required, then compile it from current source. Continue in provider order through X86ProducerPushRspStore, X86ProducerPushRspValue and the remaining PUSH chain.

Start from this receipt's run.py, setup-overlay.py, source.patch and /var/tmp/kprog-tmp/formal62/lean. For a fresh task add the new overlay before formal62 in run.py and change setup-overlay.py's old path to formal62. Before rebuilding each provider, unlink only its individual output symlink. Existing dependency artifacts are retained imports, not evidence of current-source compilation.

Provider ordering: kprog/formal/results/m5-producer-push-read-chain-20261203/provider-order.json. Following the PUSH chain, continue through HeaderReady/SubResources, SubAllocated/SubReadSite, then the retained formal16 dependency scan and PublicQueries-final-source2.lean. This session ends at the three-provider step named in its prompt.

No external blocker. Remaining work is downstream proof migration, the full dependency scan and the full public closure suite.
