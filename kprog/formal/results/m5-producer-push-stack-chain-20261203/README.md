# PUSH stack and metadata source proof migration

Proof commit: 555ad593bf4be4707acd956d6bbf185304cc9577. Baseline: eeefb4ba7eb3390806ccbd0347cab2968bfdda12.

Six providers compile from current source: X86ProducerPushStackSource, X86ProducerPushStorageSource, X86ProducerPushMetadataSource, X86ProducerPushPointerRead, X86ProducerPushStackSetup, X86ProducerPushStackWidth. Five proof files changed (+82/-68); zero runtime production lines changed. The pointer-read provider compiles unchanged. The source-dependent definitions are noncomputable. Stack temporary identifiers follow current exported source 252/253; storage identifiers follow 232/233 and width returns 25/39. The stack-index expression preserves the exported outer cast to signed long, still evaluating to 40. The 14-step stack setup and 25-step setup/width execution theorems compile with their existing contracts.

Metadata extraction preserves the two actual preparation statements (first slot and end offset) before the six original clearing stages. The stage guards use current source flag identifiers 14/16/18/20/22/24. The source theorem includes both preparation statements; all six stage equations and flag-name equations are kernel checked. Diagnostic source-shape commands and their logs are retained.

All 22 public theorem type/axiom query pairs pass. Their closures contain neither sorryAx nor Lean.ofReduceBool. Existing imported semantic boundaries, including pointer-valued unsigned-long ADD, remain at their imported boundary.

Every invocation uses CPUs 16-19 and -j2 with the inherited 8 GiB summed-PSS guard. No memory cutoff occurred. Logs retain every attempt, command, source hash and starting patch. Retained dependency artifacts supply imports and do not establish current-source compilation of those dependency modules.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
| X86ProducerPushMetadataSource-identifiers | 1 | 1.31 | 1823621 |
| X86ProducerPushMetadataSource-metadata-shape | 0 | 1.41 | 1821939 |
| X86ProducerPushMetadataSource-stack-current | 0 | 1.31 | 1822380 |
| X86ProducerPushPointerRead-pointer-original | 0 | 2.45 | 1759647 |
| X86ProducerPushStackSetup-stack-current | 0 | 2.08 | 1883084 |
| X86ProducerPushStackSetup-stack-updated | 1 | 2.24 | 1879366 |
| X86ProducerPushStackSource-migrated | 0 | 1.27 | 1815640 |
| X86ProducerPushStackSource-original | 1 | 1.33 | 1819096 |
| X86ProducerPushStackWidth-stack-current | 0 | 13.19 | 4734258 |
| X86ProducerPushStorageSource-current | 1 | 1.38 | 1815137 |
| X86ProducerPushStorageSource-identifiers | 0 | 1.37 | 1813281 |
| X86ProducerPushStorageSource-migrated | 1 | 1.34 | 1819542 |
| X86ProducerPushStorageSource-source-diagnostic | 1 | 1.29 | 1822728 |
| X86ProducerPushStorageSource-source-shapes | 1 | 1.27 | 1822331 |
| X86ProducerPushStorageSource-updated | 1 | 1.40 | 1821704 |
| inspect-index | 0 | 1.18 | 1801105 |
| inspect-stages | 0 | 1.37 | 1795425 |
| public-closure | 0 | 1.15 | 1761832 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts inventory application-named ClightRefinement source modules and theorem/lemma declarations, including private/protected declarations. counts.json compares committed source blobs and recomputes declarations. These counts are independent of dependency-build coverage. The full dependency scan and 1,317-query suite remain pending; 353 blocked modules is the previous full-scan observation. Zero verifier loads and zero timing runs were performed. kprog/verify remains at tree 4bab618b8750593eaf1f2ca06a03853834558849.

## Exact next step

Compile and migrate kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushMetadataSelect.lean against the completed providers. Its certificate must execute both preserved metadata preparation statements before the six stages. Continue through X86ProducerPushMetadataClearSource, ClearAddress, Clear, Current, Execute, Prefix, StorageSetup and the rest of the PUSH chain. The selected clearing source still expects the old byte-tag read/store and needs the current shared-tagword contract. Provider order: kprog/formal/results/m5-producer-push-read-chain-20261203/provider-order.json. Then continue HeaderReady/SubResources and SubAllocated/SubReadSite before the formal16 full dependency scan and PublicQueries-final-source2.lean.

Start from this receipt's run.py, setup-overlay.py, compile.sh, source.patch, InspectStages.lean, InspectIndex.lean and /var/tmp/kprog-tmp/formal64/lean. For the next task prepend its overlay before formal64 in run.py and change setup-overlay.py's old path to formal64. Unlink only the individual output symlink of each rebuilt module.

No external blocker. Remaining work is downstream proof migration, full dependency compilation and the complete closure suite. This session ends after the six-provider stack/metadata-source step.
