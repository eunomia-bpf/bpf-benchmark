# PUSH shared tag-word clearing execution

Proof commit: a64f0bcea4e1413ccabfc4b158a982f634bf9535. Baseline: aec03f9895833770e85232b6074a0fb8313068c1.

Two current-source providers compile: X86ProducerPushMetadataClearWord, X86ProducerPushMetadataClear. Proof delta +323/-59; runtime production lines changed: 0.

ClearWord composes all nine actual PUSH commands and both nested loops. The source reads the shared-word pointer at byte 64, loads its volatile Mint64 value, copies/masks/inserts zero into the slot5 four-bit field, rereads the pointer, stores the updated word, reads the slot5 value pointer at byte 56, and stores the volatile null pointer. Exact source temporary writes remain in the final environment.

Clear.execute constructs both stores from writable rights and exposes CC.Star of CC.Step2 for the real source. Its conclusions retain the masked word and null readbacks, access permissions, nextblock and unrelated-block load frame. Clear.stable retains the binding, source index, source width and saved PUSH input. The volatile builtin execution states their nonvolatile backing-block premises. All 9 public theorem type/axiom query pairs pass with neither sorryAx nor Lean.ofReduceBool in their closures. Existing imported semantic boundaries, including pointer-valued unsigned-long ADD, remain.

Invocations use CPUs 16-19 and -j2 under the inherited 8 GiB summed-PSS guard. Each attempt retains its log, source hashes and starting tracked diff. The committed source.patch includes the new proof provider. The inspection establishes that the PUSH and call-frame clearing source statements differ; the provider specializes the existing call-frame composition to the actual PUSH identifiers.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
| X86ProducerPushMetadataClear-final | 0 | 1.28 | 1819460 |
| X86ProducerPushMetadataClear-stores | 1 | 0.27 | 187429 |
| X86ProducerPushMetadataClearWord-bounded | 1 | 1.72 | 1831088 |
| X86ProducerPushMetadataClearWord-compose | 1 | 1.54 | 1827698 |
| X86ProducerPushMetadataClearWord-final | 0 | 1.65 | 1826464 |
| X86ProducerPushMetadataClearWord-first | 1 | 1.25 | 1811620 |
| X86ProducerPushMetadataCurrent-next-boundary | 1 | 2.18 | 1820078 |
| inspect | 1 | 1.14 | 1804580 |
| public-closure | 0 | 1.14 | 1772164 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

These counts inventory application-named ClightRefinement source modules and theorem/lemma declarations, independent of dependency-build coverage. counts.json compares committed source blobs and recomputes declarations. Retained dependency artifacts supply imports; the full dependency scan and 1,317-query suite remain pending. The previous full-scan observation was 353 blocked modules. Verifier loads: 0. Timing runs: 0. Verification-tool tree: 4bab618b8750593eaf1f2ca06a03853834558849.

## Exact next step

Migrate X86ProducerPushMetadataCurrent.lean. logs/X86ProducerPushMetadataCurrent-next-boundary.log records four errors: its source-12 tag block disagrees with the shared tag place, and its ghost View constructor supplies four fields where the current View has five, including words. Update preserve to the current shared-word store and slot5 pointer place, preserving caller/header/cache/GPR frames and constructing the numeric word witness for every shared-tag slot from the real masked-word store and pointer-store frame.

Then migrate MetadataExecute to extract the actual shared word from result.ghost_view.words, thread it through temps and Clear.execute, supply the existing nonvolatile backing-block evidence, and compose CC.Star rather than the old 13-step InternalRun. Continue MetadataPrefix, StorageSetup and the rest of the PUSH provider order at kprog/formal/results/m5-producer-push-read-chain-20261203/provider-order.json, then HeaderReady/SubResources and SubAllocated/SubReadSite before the full dependency scan and PublicQueries-final-source2.lean.

Start from this receipt's run.py, compile.sh, setup-overlay.py, source.patch, PublicQueries.lean, next-boundary log, the two committed clearing providers, and /var/tmp/kprog-tmp/formal66/lean. Prepend the next overlay ahead of formal66 and change setup-overlay.py's old path to formal66. Unlink only each rebuilt module's individual output symlink. No external blocker. This session ends after the two-provider clearing execution step.
