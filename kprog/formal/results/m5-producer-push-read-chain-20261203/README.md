# PUSH reader continuation migration and RSP source boundary

Proof commit: 75a47991e7a3359c0b4794522056f81afd564b57. Baseline: 0ebf121d0a21d659fa51d337ca9921472e88f174.

X86ProducerPushRead.continuation and X86ProducerPushReadReturn.save, following and temps now have noncomputable declarations for the current generated export. The proof-source diff is +4/-4 lines in two modules. Removing those four declaration modifiers reproduces the baseline source byte for byte. Theorem statements and proof bodies are identical. Runtime production code is unchanged.

X86ProducerPushReadValue compiles from current source. X86ProducerPushRead and X86ProducerPushReadReturn move from retained failed current-source attempts to successful current-source builds. Their successful command receipts match the committed source hashes. All nine public theorem type/axiom query pairs pass, with neither sorryAx nor Lean.ofReduceBool in their closures. CC.externalFunctionsSem and CC.inlineAssemblySem remain visible imported boundaries.

The batch reached X86ProducerPushRspSource. Its first compile reported noncomputable declarations. A retained draft adds those modifiers and exposes two remaining source mismatches: reads names _t'230 where the current third statement writes _t'256 and reads through _t'255; stackLoop names fragments 27/28 where the actual post-reader sequence contains loop fragments 47/48. InspectRspNarrow.lean checks and logs those actual expressions. The noncompiling RSP modifier draft is retained in rsp-source-draft.patch; the tracked RSP source equals the baseline. The original broad inspection attempt and its type error are retained separately.

CPU affinity is 16-19, each Lean invocation uses -j2, and the inherited summed-PSS guard records no memory cutoff. Peak observed PSS is 5006395 KiB.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
| X86ProducerPushRead-current | 1 | 27.07 | 5006395 |
| X86ProducerPushRead-migrated1 | 0 | 27.84 | 5005546 |
| X86ProducerPushReadReturn-current | 1 | 1.75 | 1862126 |
| X86ProducerPushReadReturn-migrated1 | 0 | 1.43 | 1843039 |
| X86ProducerPushReadValue-current | 0 | 1.21 | 1775453 |
| X86ProducerPushRspSource-current | 1 | 1.86 | 1886891 |
| X86ProducerPushRspSource-migrated1 | 1 | 1.87 | 1886212 |
| inspect-rsp-narrow | 0 | 1.31 | 1798827 |
| inspect-rsp | 1 | 1.33 | 1811357 |
| public-closure | 0 | 1.26 | 1777705 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

The application counts are application-named ClightRefinement source modules and theorem/lemma declarations, including private/protected declarations. They are source inventories, independent of dependency-build coverage. counts.json verifies all retained application source blobs against both commits and recomputes the declaration counts. No full-scan or application verification-count change is established by this step. No verifier load or timing run was performed; kprog/verify is unchanged.

## Next step

Start with kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushRspSource.lean and this directory's rsp-source-draft.patch, logs/X86ProducerPushRspSource-migrated1.log and logs/inspect-rsp-narrow.log. Migrate that source certificate to the actual third temporary and loop fragments. Compile it from current source into a new task overlay, then continue with X86ProducerPushExitSource and the subsequent entries of provider-order.json. The RSP address/read providers still mention the previous temporary identifiers and need to follow the actual source expression.

Use /var/tmp/kprog-tmp/formal59/lean for the three freshly compiled reader artifacts and its per-file links to earlier dependencies. Remove an individual output link before compiling a provider locally. Artifact presence establishes no current-source compatibility result. continue.py contains the retained compiler-driven modifier migration; its existing attempt labels and receipts are immutable, so use fresh labels for changed source.

After the provider chain compiles, migrate HeaderReady/SubResources to the current 19-entry header and shared tag-word contract, then SubAllocated/SubReadSite, the full dependency scan and the 1,317-query suite. The earlier 353 blocked modules remain open. Formal16 topo-guarded.py and PublicQueries-final-source2.lean remain the full-scan starting points. Pointer-valued unsigned-long ADD remains at its imported boundary.

This session completes the reader continuation migration and records the next RSP source diagnosis. No external blocker. The remaining internal boundary is the current-source RSP certificate migration, followed by the rest of the provider chain and header/resource contracts.
