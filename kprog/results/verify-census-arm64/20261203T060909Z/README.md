# arm64 per-program census continuation

Run `/workspaces/kprog-raw/acensus10`. Receipt UTC 20261203T060909Z.
Fresh Cilium: {'accepted': 7}. Each generated B was loaded once on spark-9773 or spark-d5fe with verification-tool commit `c6db3ef927932077af2c9cbe7b9507c483d222f9`. The source start/end commit and B SHA256 are recorded per request in identities.json.

| Application | Before accepted / loaded | After accepted / loaded | Baseline accepted / with P |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 22/23 |
| cilium | 17/27 | 20/27 | 10/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 4/5 | 4/5 | 4/6 |
| tetragon | 49/104 | 49/104 | 49/114 |
| tracee | 47/79 | 47/82 | 62/154 |

Total 144/242 accepted, 98 refused, 73 pending, 10 generation failures. Against the 12-02 baseline: 14 gains and 9 losses.

The table merges the preceding receipt, newly collected original worker results, and the fresh Cilium results. Earlier translations and verdicts remain preserved in their run archives. Every row names the actual source commit; the full current-master census remains in progress. records.tar.gz preserves retained records and checker logs; the fresh input/result archives preserve the new B, proof, requests and guest evidence.

Remaining baseline accepted-to-refused requests, each a separate follow-up problem:
- `post-1VzzDW` (tracee), source `88e7f07cde33e39795ea2809984735972e0e1a7d`, phase `batch057`; current-master load and introducing-commit attribution pending.
- `post-5FEYzJ` (tracee), source `d30b94638069744297efea74d65e89a84f517770`, phase `batch062`; current-master load and introducing-commit attribution pending.
- `post-72bGZy` (tracee), source `0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07`, phase `batch048`; current-master load and introducing-commit attribution pending.
- `post-99gl2T` (tracee), source `23829825fc9a6327034eb0bb431d2186da51c2c3`, phase `batch069`; current-master load and introducing-commit attribution pending.
- `post-bbLKpz` (tracee), source `0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07`, phase `batch049`; current-master load and introducing-commit attribution pending.
- `post-lqCV6u` (tracee), source `694de620c9bb314224566dbc63c79e61fa249477`, phase `batch042`; current-master load and introducing-commit attribution pending.
- `post-VZF03L` (cilium), source `694de620c9bb314224566dbc63c79e61fa249477`, phase `batch043`; current-master load and introducing-commit attribution pending.
- `post-Z1F4cY` (cilium), source `069092a5cdcb38a0878754a2dee9df4aabbd1907`, phase `batch030`; current-master load and introducing-commit attribution pending.
- `post-jWjzAG` (cilium), source `069092a5cdcb38a0878754a2dee9df4aabbd1907`, phase `batch032`; current-master load and introducing-commit attribution pending.

Next: collect retained workers with index-inputs.py --collect and acensus4-index.py. Start the merged index from this receipt identities.json[retained]. Generate fresh B for old refusals/generation failures affected by later generator changes; load each new B once. For baseline losses still refused at current master, bisect only those losses to identify the introducing commit.

Production changes: 0. The acensus2 workers and acensus10 generation PID 1351144 continue. Seven of the 27 Cilium requests are loaded in this step; the other 20 remain for the next session. Raw helper scripts package.py and collect.py resume this work without selecting an already packaged request.

The retained attribution identifies ae7e9d474b as the introducing commit for post-Z1F4cY and post-jWjzAG. The repair ab681a116d is recorded in the preceding handoff; these two requests await the remaining Cilium refresh. The other seven retained-source losses await current-master loading before attribution.
