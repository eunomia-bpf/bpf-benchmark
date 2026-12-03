# arm64 per-program census continuation

Run `/workspaces/kprog-raw/acensus11`. Receipt UTC 20261203T061611Z.
This step loaded 12 newly generated Cilium translations: 11 accepted and one refused. The cumulative acensus10/acensus11 refresh has 18 accepted and one refused across 19 requests. Each generated B was loaded once on spark-9773 or spark-d5fe with verification-tool commit `c6db3ef927932077af2c9cbe7b9507c483d222f9`. The source start/end commit and B SHA256 are recorded per request in identities.json.

| Application | Before accepted / loaded | After accepted / loaded | Baseline accepted / with P |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 22/23 |
| cilium | 20/27 | 24/27 | 10/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 4/5 | 4/5 | 4/6 |
| tetragon | 49/104 | 49/104 | 49/114 |
| tracee | 47/82 | 47/84 | 62/154 |

Total 148/244 accepted, 96 refused, 71 pending, 10 generation failures. Against the 12-02 baseline: 15 gains and 6 losses.

The table merges the preceding receipt, newly collected original worker results, and the fresh Cilium results. Earlier translations and verdicts remain preserved in their run archives. Every row names the actual source commit; the full current-master census remains in progress. records.tar.gz preserves retained records and checker logs; the fresh input/result archives preserve the new B, proof, requests and guest evidence.

Remaining baseline accepted-to-refused requests, each a separate follow-up problem:
- `post-1VzzDW` (tracee), source `88e7f07cde33e39795ea2809984735972e0e1a7d`, phase `batch057`; current-master load and introducing-commit attribution pending.
- `post-5FEYzJ` (tracee), source `d30b94638069744297efea74d65e89a84f517770`, phase `batch062`; current-master load and introducing-commit attribution pending.
- `post-72bGZy` (tracee), source `0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07`, phase `batch048`; current-master load and introducing-commit attribution pending.
- `post-99gl2T` (tracee), source `23829825fc9a6327034eb0bb431d2186da51c2c3`, phase `batch069`; current-master load and introducing-commit attribution pending.
- `post-bbLKpz` (tracee), source `0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07`, phase `batch049`; current-master load and introducing-commit attribution pending.
- `post-lqCV6u` (tracee), source `694de620c9bb314224566dbc63c79e61fa249477`, phase `batch042`; current-master load and introducing-commit attribution pending.

Next: collect retained workers with index-inputs.py --collect and acensus4-index.py. Start the merged index from this receipt identities.json[retained]. Generate fresh B for old refusals/generation failures affected by later generator changes; load each new B once. For baseline losses still refused at current master, bisect only those losses to identify the introducing commit.

No production paths changed. The retained acensus2 workers continue.

Completed batch: `acensus11-01-a` and `acensus11-01-b`, six requests each. Both guests reported six verdicts, status 0, and normal power down. Input archive member hashes were checked against fresh-identity.json.

`post-VZF03L`, `post-Z1F4cY`, and `post-jWjzAG` are accepted in this fresh batch. The latter two retain their earlier attribution to `ae7e9d474b` and repair `ab681a116d`. Cilium has zero retained baseline losses in this receipt.

`post-PifVKb` (`cil_to_container`) was refused at B2561, `invalid func unknown#-1`, processed 1419 instructions, source `553665f5692e7436f6907ca61b73061c1e9dbb6a`. B2558 masks w2 to 255; its known value is zero; B2559 takes the branch to the unknown helper call at B2561. The checker refusal is preserved in post-PifVKb-checker-excerpt.txt and its full log. This request was already refused in the baseline.

Generation records for `post-L40QZp` and `post-jihsHD` show attempt 2 and different source start/end commits; those exact identities are retained. The committed generation-source-ranges.json audit found no changed generator, stock-path, verification-tool, or trusted-service source paths across either range. The census retains its per-program source identities.

Exact next step: keep the retained generators running. From `/workspaces/kprog-raw/acensus10/`, package only the eight requests absent from fresh-identity.json with `python3 package.py acensus12-01`; wait for nonempty phases. Load on both Sparks using the retained load.py, then collect.py. Start the next merged index from this receipt identities.json[retained]. Six Tracee losses still require a fresh master generation/load and, only if refused, introducing-commit attribution.
