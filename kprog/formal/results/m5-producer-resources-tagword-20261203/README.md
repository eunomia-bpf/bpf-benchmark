# PUSH allocation resources: current header and shared word

Proof commit: a1cb670d4fc6146ab418871aa2d8f984023aabc8. Baseline: 10f6fd87ecdbe6065be537fd1d0c21627c80b7ab.

X86ProducerPushResources now compiles from current source. The native-base object is source row 9 of the current 19-entry header, and the existing allocation frame preserves each ghost view's shared Mint64 word witness. The proof-source diff is +6/-3 lines in one module. No runtime production path changed. The allocation, load and permission contracts retain their existing premises.

This prerequisite moves from 0/1 to 1/1 current-source builds. The retained current diagnostic reports the row 14/row 9 mismatch and the missing fifth View field. The fixed build has an empty compiler log. Its four public theorem type/axiom query pairs pass, with neither sorryAx nor Lean.ofReduceBool in their closures. PublicQueries.lean contains the exact queries. CPU affinity is 16-19, Lean uses -j2, and the retained 8 GiB summed-PSS guard records no memory cutoff.

| Invocation | Exit | Seconds | Peak PSS KiB | Memory cutoff |
| --- | ---: | ---: | ---: | --- |
| X86ProducerPushResources-baseline | 1 | 0.30 | 500 | False |
| X86ProducerPushResources-current | 1 | 1.81 | 1806617 | False |
| X86ProducerPushResources-fixed | 0 | 1.34 | 1791914 | False |
| X86ProducerPushResources-migrated | 1 | 0.30 | 11635 | False |
| public-closure | 0 | 1.16 | 1747239 | False |

The baseline and migrated attempts report a missing PushBody import because this session's initial overlay did not yet contain per-file links to the preceding overlay. The current invocation uses those links and records the actual source-contract failures. Each attempt is retained in logs and summary.json.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

counts.json inventories application-named ClightRefinement source modules and all theorem/lemma declarations, including private/protected ones. The application source blob lists are identical across the baseline and proof commits. These are source inventories, not full dependency-build counts. The formal56 four-target batch remains at its retained 2/4 result; this step does not rebuild those targets. The full dependency scan, earlier 353 blocked modules and 1,317-query suite remain open. No stock-verifier load or timing run was performed; kprog/verify is unchanged. Pointer-valued unsigned-long ADD remains at its imported boundary.

## Next step

Rebuild the PUSH providers needed by HeaderReady in dependency order, beginning with X86ProducerPushTemporaries and X86ProducerPushOperand after the newly compiled PushResources. provider-order.json records current source hashes and resolved import artifacts for the complete producer dependency chain. Entries resolving to the shared .lake build require a current-source compatibility check; artifact presence alone establishes no current-source build result. The retained HeaderReady/SubResources diagnostics in m5-producer-body-tagword-20261203 show imported Fin 24 contracts mixed with the current Fin 19 source. Their consumers also need the current physical field offsets, so a bare Fin substitution is insufficient.

After that provider chain compiles, migrate HeaderReady and SubResources, then SubAllocated/SubReadSite and their 19 query pairs, then the full scan and the 1,317-query suite. Start with this directory's compile.sh, run.py, PublicQueries.lean, provider-order.json and source.patch; use /var/tmp/kprog-tmp/formal57/lean as the import overlay. Its fresh PushResources artifact is local; other files link per-file to formal56's dependency set. Raw output is retained here on the PVC. Formal16's topo-guarded.py and PublicQueries-final-source2.lean remain the full-scan starting points.

This session completes one prerequisite proof migration. No external blocker. The remaining internal boundary is the current-source PUSH provider chain and the HeaderReady/SubResources contracts.
