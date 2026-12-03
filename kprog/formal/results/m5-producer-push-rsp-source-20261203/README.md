# PUSH RSP source certificate migration

Proof commit: 6d6c6f50ac11103817d77dcca17f0d4b82908aa8. Baseline: bd2b775ef98e6427d62c8f77aea46f7b71f7db7e.

X86ProducerPushRspSource now names the actual exported RSP input temporaries 254/255/256 and stack loop fragments 47/48. Source-derived definitions are noncomputable. The proof-source diff is +16/-16 lines in one module; runtime production code has zero changed lines. The actual first, second and third assignments and following loop are printed by InspectRsp.lean in logs/inspect-rsp.log.

The migrated module compiles from current source, with the successful source hash matching the committed source. All five public theorem type/axiom query pairs pass, with neither sorryAx nor Lean.ofReduceBool in their closures. CC.externalFunctionsSem and CC.inlineAssemblySem remain visible imported boundaries. This step completes one source-certificate migration.

The first attempt found a missing dependency link in the new output overlay. The second attempt exposed the remaining stale second temporary. The retained public-closure attempt before a successful module build also reported its missing output. All attempts, patches, commands and receipts remain recorded. The final compile completes in 1.86 seconds with 1885860 KiB observed peak PSS; the closure query completes in 1.17 seconds. Each invocation uses CPUs 16-19 and -j2 under the inherited 8 GiB summed-PSS guard; no cutoff occurred.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
| X86ProducerPushRspSource-migrated1 | 1 | 0.28 | 196975 |
| X86ProducerPushRspSource-migrated2 | 1 | 1.89 | 1886260 |
| X86ProducerPushRspSource-migrated3 | 0 | 1.86 | 1885860 |
| inspect-rsp | 0 | 1.30 | 1802283 |
| public-closure-final | 0 | 1.17 | 1747631 |
| public-closure | 1 | 0.27 | 5431 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Application counts are application-named ClightRefinement source modules and theorem/lemma declarations, including private/protected declarations. They are source inventories, independent of dependency-build coverage. counts.json verifies identical application source blobs at both commits and recomputes declaration counts. The full dependency scan and 1,317-query suite were not run in this step; the earlier 353 blocked modules remain the last full-scan observation. No verifier load or timing run occurred; kprog/verify is unchanged.

## Exact next step

Compile kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushExitSource.lean from current source into the next task overlay, then follow kprog/formal/results/m5-producer-push-read-chain-20261203/provider-order.json. Start from this directory's run.py and the fresh /var/tmp/kprog-tmp/formal60/lean overlay. It contains the new RSP source artifact and per-file links to formal59 dependencies. Before compiling a module remove its individual output symlink; artifact presence alone establishes no current-source build result. setup-overlay.py records overlay construction for a fresh target path.

The later X86ProducerPushRspAddress.lean still names temporary 229 for currentRead and 228 for target; inspect the current expressions when migrating that provider. The new source reads certificate uses 254/255/256. Continue through the provider chain, then HeaderReady/SubResources (19-entry header and shared tag word), SubAllocated/SubReadSite, formal16 topo-guarded.py full dependency scan and PublicQueries-final-source2.lean 1,317-query suite. Pointer-valued unsigned-long ADD remains at its imported boundary.

No external blocker. Remaining work is the provider chain and downstream contracts, followed by the complete dependency and closure scans.
