# PUSH exit frame source certificate migration

Proof commit: e890ad505299c66c38bd6bd61cce16a08c37c282. Baseline: 71b7b5748cdc76a2e7c743bdf5199b0c5b63772b.

X86ProducerPushExitSource marks its source-derived bodies definition noncomputable because the current export's identifiers are noncomputable. Its source equality, two-transition loop completion, and composed loop completion proofs compile unchanged. The proof diff is +1/-1 line; runtime production changes are zero lines.

All three public theorem type/axiom query pairs pass with neither sorryAx nor Lean.ofReduceBool in their closures. The source theorem uses propext, Classical.choice and Quot.sound. The execution theorems also expose CC.externalFunctionsSem and CC.inlineAssemblySem as imported boundaries. Pointer-valued unsigned-long ADD remains at its imported boundary.

The original compilation refused the computable definition. The migrated current-source compilation completes in 1.29 seconds with observed peak PSS 1804672 KiB. Closure queries complete in 1.12 seconds. Each invocation uses CPUs 16-19 and -j2 under the inherited 8 GiB summed-PSS guard; no cutoff occurred. Commands, source hashes, patches and all attempts are retained.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
| X86ProducerPushExitSource-migrated | 0 | 1.29 | 1804672 |
| X86ProducerPushExitSource-original | 1 | 1.29 | 1804077 |
| public-closure | 0 | 1.12 | 1766292 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are application-named ClightRefinement source modules and theorem/lemma declarations including private/protected declarations. They are source inventories, independent of dependency-build coverage. counts.json compares committed source blobs and recomputes the declarations. This step builds one provider. The full scan and 1,317-query suite remain pending; 353 blocked modules is the previous full-scan observation. There were zero verifier loads and zero timing runs; kprog/verify is unchanged.

## Exact next step

Compile kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushPrefix.lean from current source, then X86ProducerPushReadPrefix.lean, then X86ProducerPushRspAddress.lean, following kprog/formal/results/m5-producer-push-read-chain-20261203/provider-order.json. Start with this receipt's run.py, setup-overlay.py and the fresh /var/tmp/kprog-tmp/formal61/lean output overlay. For a fresh task replace formal61 in run.py with the new overlay and update setup-overlay.py to take formal61 as its old path. Before building each module remove only its individual output symlink. Existing dependency links are retained artifacts, not evidence of current-source compilation.

X86ProducerPushRspAddress still names currentRead temporary 229 and target temporary 228, while the current RSP source uses 254/255/256; inspect the current exported expressions before migrating that provider. Continue through HeaderReady/SubResources (19-entry header and shared tag word), SubAllocated/SubReadSite, then formal16 topo-guarded.py and PublicQueries-final-source2.lean. End this session at the completed source-certificate migration as instructed.

No external blocker. The remaining work is provider migration, the full dependency scan and the full public closure suite.
