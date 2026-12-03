# Producer PUSH shared-word metadata continuation

Baseline: 90e302c1e4acbb7cd10ef7355483d51048a4198e.
Proof commits: 3a14e2256e40150b693754800533f589696f1aaf, 692f4e362cfd9e07e42830f97871b67d489a8292.
Five current-source providers compile: X86ProducerPushMetadataCurrent, X86ProducerPushMetadataExecute, X86ProducerPushMetadataPrefix, X86ProducerPushStorageSetup, X86ProducerEffectiveWidth.
Proof delta +50/-33; runtime production lines changed: 0.

MetadataCurrent preserves header/cache/GPR/caller frames across the Mint64 store in source row 8 and the slot5 pointer store in source row 7. Every ghost slot obtains its numeric word witness from the real shared-word store and the pointer-store frame.

MetadataExecute derives the actual zero-word read from ready.shared_word, the function-entry allocation frame, and the RSP store's unrelated-block frame. It supplies existing nonvolatile-block evidence and composes the actual volatile load/stores with CC.Star. The metadata prefix retains the masked Mint64 readback, the exact source temporaries, and the original trace. StorageSetup uses current source temporaries 232/233. EffectiveWidth and the dependent proof definitions are marked noncomputable to match imported source definitions. The proof introduces no extra caller assumption. Pointer-valued unsigned-long ADD remains at its imported boundary.

All 10 public theorem type/axiom query pairs pass with neither sorryAx nor Lean.ofReduceBool in their closures. Each rebuilt provider's successful invocation records the final source hash. Invocations use CPUs 16-19, -j2 and the inherited 8 GiB summed-PSS guard. Logs, invocation receipts, starting tracked diffs, and the source patch are retained here. Diff inspection and git diff --check pass.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
| X86ProducerEffectiveWidth-final | 0 | 11.79 | 4723352 |
| X86ProducerEffectiveWidth-next-boundary | 1 | 12.33 | 4724165 |
| X86ProducerPushMetadataCurrent-final | 1 | 1.14 | 1822464 |
| X86ProducerPushMetadataCurrent-v2 | 0 | 1.25 | 1810717 |
| X86ProducerPushMetadataExecute-first | 1 | 1.89 | 1908061 |
| X86ProducerPushMetadataExecute-v2 | 0 | 2.04 | 1911252 |
| X86ProducerPushMetadataPrefix-final | 1 | 1.15 | 1810268 |
| X86ProducerPushMetadataPrefix-v2 | 0 | 1.14 | 1812925 |
| X86ProducerPushStorageSelect-final | 1 | 1.40 | 1838351 |
| X86ProducerPushStorageSetup-final | 0 | 1.88 | 1919445 |
| X86ProducerPushStorageSetup-v2 | 1 | 2.41 | 1926907 |
| current-closure | 0 | 1.01 | 1726928 |
| final-public-closure | 0 | 1.12 | 1760764 |
| public-closure | 1 | 0.51 | 489690 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

The counts inventory application-named ClightRefinement source modules and theorem/lemma declarations. counts.json compares committed application source blobs and recomputes declarations. Retained dependency artifacts supply imports. The full dependency scan and the 1,317-query suite remain pending. The previous full-scan observation was 353 blocked modules. Verifier loads: 0; timing runs: 0. Verification-tool tree: 4bab618b8750593eaf1f2ca06a03853834558849.

## Exact next step

Migrate X86ProducerPushStorageSelect.lean, starting from logs/X86ProducerPushStorageSelect-final.log and the current X86ProducerPushStorageSource.lean. The retained attempt reports noncomputable dependencies, two certificate paths with no executable successor, stale output temporary assertions, and the first widthCall source identity mismatch. Reconcile firstStart, secondStart, cache_inputs and the two width-call return identifiers with the current source; retain the real branches and CC.Step2 semantics. MetadataExecute and MetadataPrefix are already migrated and kernel checked.

Then follow the provider order at kprog/formal/results/m5-producer-push-read-chain-20261203/provider-order.json from PushCacheAddress onward, followed by HeaderReady/SubResources and SubAllocated/SubReadSite, the full dependency scan, and PublicQueries-final-source2.lean.

Start from this receipt's compile.sh, run.py, setup-overlay.py, source.patch, PublicQueries.lean, and /var/tmp/kprog-tmp/formal67/lean. Prepend the next overlay ahead of formal67 and change setup-overlay.py's old path to formal67. Unlink only the individual output symlink of a module being rebuilt. This session ends after the five-provider metadata continuation step. No external blocker.
