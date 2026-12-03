# arm64 per-program census continuation

Run `/workspaces/kprog-raw/acensus12`. Receipt UTC 20261203T062341Z.
Cumulative fresh Cilium: 24 accepted and 3 refused across 27 requests. This step loaded the final eight requests: six accepted and two refused. Each generated B was loaded once on spark-9773 or spark-d5fe with verification-tool commit `c6db3ef927932077af2c9cbe7b9507c483d222f9`. The source start/end commit and B SHA256 are recorded per request in identities.json.

| Application | Before accepted / loaded | After accepted / loaded | Baseline accepted / with P |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 22/23 |
| cilium | 24/27 | 24/27 | 10/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 4/5 | 4/5 | 4/6 |
| tetragon | 49/104 | 49/104 | 49/114 |
| tracee | 47/84 | 47/88 | 62/154 |

Total 148/248 accepted, 100 refused, 67 pending, 10 generation failures. Against the 12-02 baseline: 15 gains and 7 losses.

The table merges the preceding receipt, newly collected original worker results, and the fresh Cilium results. Earlier translations and verdicts remain preserved in their run archives. Every row names the actual source commit; the full current-master census remains in progress. records.tar.gz preserves retained records and checker logs; the fresh input/result archives preserve the new B, proof, requests and guest evidence.

Remaining baseline accepted-to-refused requests, each a separate follow-up problem:
- `post-1VzzDW` (tracee), source `88e7f07cde33e39795ea2809984735972e0e1a7d`, phase `batch057`; current-master load and introducing-commit attribution pending.
- `post-5FEYzJ` (tracee), source `d30b94638069744297efea74d65e89a84f517770`, phase `batch062`; current-master load and introducing-commit attribution pending.
- `post-72bGZy` (tracee), source `0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07`, phase `batch048`; current-master load and introducing-commit attribution pending.
- `post-99gl2T` (tracee), source `23829825fc9a6327034eb0bb431d2186da51c2c3`, phase `batch069`; current-master load and introducing-commit attribution pending.
- `post-HXZjsk` (tracee), source `e0c678616dc8a1dcefbd5347e945d01896bc792e`, phase `batch085`; current-master load and introducing-commit attribution pending.
- `post-bbLKpz` (tracee), source `0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07`, phase `batch049`; current-master load and introducing-commit attribution pending.
- `post-lqCV6u` (tracee), source `694de620c9bb314224566dbc63c79e61fa249477`, phase `batch042`; current-master load and introducing-commit attribution pending.

Next: collect retained workers with index-inputs.py --collect and acensus4-index.py. Start the merged index from this receipt identities.json[retained]. Generate fresh B for old refusals/generation failures affected by later generator changes; load each new B once. For baseline losses still refused at current master, bisect only those losses to identify the introducing commit.

No production paths changed. The retained acensus2 workers continue.

Completed batch: `acensus12-01-a` and `acensus12-01-b`, four requests each. Both guests reported four verdicts, status 0, and normal power down. archive-hash-checks.json records hashes for every fresh input archive member. generation-source-ranges.json records all eight source start/end identities and empty source diffs; no generator, stock-path, verification-tool, or runner source paths changed across the three changing commit ranges.

`post-nYtus7` refused at B5816, `R1 invalid mem access 'scalar'`, processed 5164: B5608 loads scalar R1 from fp-232, spills it to fp-200, B5814 reloads it, B5815 adds 32, and B5816 stores through it. It was already refused in the baseline.
`post-tPFH2B` refused at B7301, `R2 min value is outside of the allowed memory range`, processed 6039: R2 refers to the 288-byte .bss.kprog_stac map value, and B7301 reads a byte at offset 292. It was already refused in the baseline.
The third Cilium refusal `post-PifVKb` remains recorded in the preceding receipt.

New retained baseline loss: `post-HXZjsk` (Tracee), B35062 `invalid func unknown#-1`, processed 15918, source e0c678616dc8a1dcefbd5347e945d01896bc792e, phase batch085. B35059 masks w2 to 255 and yields zero; B35060 takes the branch to the unknown call at B35062. The introducing commit remains to be attributed after a fresh master B/load. Each of the seven Tracee losses above is its own follow-up problem.

Exact next step: start from this receipt identities.json[retained] and /workspaces/kprog-raw/acensus12/receipt.py. Collect retained workers with /workspaces/kprog-raw/acensus2/index-inputs.py --collect and acensus4-index.py. Generate current-master B for the seven Tracee losses in this receipt transitions.tsv (accepted-to-refused), using the shared kprog/verify/gen.py and baseline requests.tsv; compare source paths first and preserve every earlier B. Load each new B once on the Sparks using the retained /home/yunwei37/kprog-verify/acensus10/load.py pattern and Windows OpenSSH. Attribute only losses still refused after that load, one generation/load per bisect point. The Cilium refresh is complete. 67 requests remain pending and ten have recorded generation failures.
