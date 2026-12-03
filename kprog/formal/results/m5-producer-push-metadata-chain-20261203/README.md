# PUSH metadata selection and clearing source/address migration

Proof commit: bdf8f73f3fc0dc35f32e0d1ae2e112d274a39903. Baseline: 14c5ed2668ac4dd82d15fea933bac217f116ff8c.

Three current-source providers compile: X86ProducerPushMetadataSelect, X86ProducerPushMetadataClearSource, X86ProducerPushMetadataClearAddress. Proof delta +74/-63; runtime production lines changed: 0.

MetadataSelect preserves its source-execution certificate, both preparation statements, six selection decisions, source continuation and original inputs. Its source-dependent definitions are noncomputable.

ClearSource extracts all nine primitive commands from the actual selected slot5 source. Kernel-checked equations preserve both original loops, the shared-word pointer reads, volatile Mint64 load/store, numeric word operations and volatile null pointer store. Current identifiers are 236 (read word pointer), 23 (loaded word), ___x86_nb_w__5 (working word), 235 (write word pointer), and 234 (value pointer).

ClearAddress derives current loads at binding byte 64 (shared tag-word pointer) and byte 56 (slot5 value pointer), using value stride 8 and pointer-field offset 0. It reuses the checked CallFrameClearWord layout lemmas.

All 10 public theorem type/axiom query pairs pass with neither sorryAx nor Lean.ofReduceBool in their closures. Imports retain their existing semantic boundaries, including pointer-valued unsigned-long ADD. Retained dependency artifacts supply imports and do not establish current-source compilation of every dependency.

Invocations use CPUs 16-19 and -j2 under the inherited 8 GiB summed-PSS guard. Every attempt, source hash and starting patch is retained. An initial source-inspection command reports unsupported pp.maxDepth; the subsequent compact command inspection succeeds.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
| X86ProducerPushMetadataClear-next-boundary | 1 | 2.55 | 1827075 |
| X86ProducerPushMetadataClearAddress-explicit-address | 0 | 50.41 | 2616933 |
| X86ProducerPushMetadataClearAddress-shared-word | 0 | 50.93 | 3083121 |
| X86ProducerPushMetadataClearSource-shared-word | 0 | 1.12 | 1792229 |
| X86ProducerPushMetadataSelect-migrated | 0 | 6.34 | 2068945 |
| X86ProducerPushMetadataSelect-original | 1 | 6.31 | 2071910 |
| inspect-clear | 1 | 1.38 | 1823512 |
| inspect-commands | 0 | 1.14 | 1777822 |
| public-closure | 0 | 1.01 | 1783520 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

These application counts inventory application-named ClightRefinement source modules and theorem/lemma declarations, independent of dependency-build coverage. counts.json compares committed source blobs and recomputes declarations. Full dependency scan and the 1,317-query suite remain pending; 353 blocked modules is the previous full-scan observation. Verifier loads: 0. Timing runs: 0. Verification-tool tree: 4bab618b8750593eaf1f2ca06a03853834558849.

## Exact next step

Migrate kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushMetadataClear.lean against ClearSource.command and ClearAddress.tag_value/pointer_value. Its current theorem still specifies the old byte-tag Mint8unsigned store, bytes 96/104, old temporaries and 13 transitions. Preserve the nine actual commands and both loops: read shared word pointer at byte 64, volatile Mint64 load, copy/mask/zero-insert, reread pointer, volatile Mint64 store, read slot5 pointer at byte 56, volatile Mint64 null store. Use X86CallFrameClearWord.lean as the semantic composition reference, retaining the shared word and its four-bit slot5 mask.

Then thread the updated word contract through MetadataCurrent, Execute, Prefix, StorageSetup and the rest of the PUSH chain. Provider order: kprog/formal/results/m5-producer-push-read-chain-20261203/provider-order.json. Continue HeaderReady/SubResources and SubAllocated/SubReadSite before the formal16 full dependency scan and PublicQueries-final-source2.lean.

Start from this receipt's run.py, setup-overlay.py, compile.sh, source.patch, InspectCommands.lean, PublicQueries.lean, logs/X86ProducerPushMetadataClear-next-boundary.log and /var/tmp/kprog-tmp/formal65/lean. Prepend the next overlay ahead of formal65 and change setup-overlay.py's old path to formal65; unlink only each rebuilt module's individual output symlink.

No external blocker. This session ends after the three-provider metadata selection/source/address step.
