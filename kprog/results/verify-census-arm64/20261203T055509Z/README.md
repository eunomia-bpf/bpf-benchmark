# arm64 per-program census continuation

Raw run: `/workspaces/kprog-raw/acensus9`. Retained workers: `/workspaces/kprog-raw/acensus2`.
Receipt UTC: 20261203T055509Z.

Four Tetragon requests were newly generated at `bc01d099295e54a2a835e7d18f59245fadadfb8e` and loaded once each in the stock checker on spark-9773. All four were accepted: post-Zt2wdi (851 processed instructions), post-j2sAMn (2254), post-pZNANR (2876), post-tLHZKn (844). Their previous results reported a func_info/subprogram-count mismatch. The new loads used verification-tool commit `7af777daa2130dff6b77289e410a0e3e1cdbb473`.

| Application | Before accepted / loaded | After accepted / loaded | Baseline accepted / with P |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 22/23 |
| cilium | 17/27 | 17/27 | 10/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 4/5 | 4/5 | 4/6 |
| tetragon | 45/104 | 49/104 | 49/114 |
| tracee | 47/77 | 47/79 | 62/154 |

Total: 141/239 accepted; 98 refused; 76 pending; 10 generation failures. Against the 12-02 baseline: 11 gains and 9 losses.

Every row preserves its actual generation source commit. These counts combine retained translations and the four new translations; the single-master 325-program census remains incomplete. Each old verdict remains in the retained identity records. `verifier-summaries.tsv` records one line per checker log; `records.tar.gz` preserves the records and logs behind the current table. The fresh input and result archives preserve the four new programs and their complete load evidence.

The retained-source table has these baseline accepted-to-refused requests. Fresh-master census verdicts remain pending. Attribution is preserved below where established:
- `post-1VzzDW` (tracee), retained source `88e7f07cde33e39795ea2809984735972e0e1a7d`; phase `batch057`.
- `post-5FEYzJ` (tracee), retained source `d30b94638069744297efea74d65e89a84f517770`; phase `batch062`.
- `post-72bGZy` (tracee), retained source `0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07`; phase `batch048`.
- `post-99gl2T` (tracee), retained source `23829825fc9a6327034eb0bb431d2186da51c2c3`; phase `batch069`.
- `post-bbLKpz` (tracee), retained source `0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07`; phase `batch049`.
- `post-lqCV6u` (tracee), retained source `694de620c9bb314224566dbc63c79e61fa249477`; phase `batch042`.
- `post-VZF03L` (cilium), retained source `694de620c9bb314224566dbc63c79e61fa249477`; phase `batch043`.
- `post-Z1F4cY` (cilium), retained source `069092a5cdcb38a0878754a2dee9df4aabbd1907`; phase `batch030`.
- `post-jWjzAG` (cilium), retained source `069092a5cdcb38a0878754a2dee9df4aabbd1907`; phase `batch032`.

Next step: continue collecting retained workers with index-inputs.py --collect, acensus4-index.py and acensus4-status.py under acensus2. Generate fresh B for all 27 Cilium requests and the remaining refused/generation-failed requests after ff1964cf87, using a separate output directory so earlier B stays intact. Load each newly generated B once. Check source start/end commits before calling any table a single-master census. Bisect only baseline accepted-to-refused requests still refused after their fresh-master load.

The four restored Tetragon requests are complete for this step. The retained generation and scheduling processes continue. No production paths changed.

Historical attribution: post-Z1F4cY and post-jWjzAG were turned by `ae7e9d474b32355d1bdd8cfd11eb5226f15bdefd`, as recorded in acensus2/acensus4-loss-attribution.json and regression-bisect.tsv. Their repair `ab681a116d` is already in master; the pending all-Cilium census refresh must incorporate it. The other seven retained-source losses need a fresh-master result before historical attribution.
