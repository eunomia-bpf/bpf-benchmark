# arm64 per-program census continuation

UTC 20261203T080339Z; predecessor `20261203T074606Z`; retained raw records `/workspaces/kprog-raw/acensus2/`; refresh records `/workspaces/kprog-raw/acensus16`.

Collected 5 additional original first-load results. Refreshed verdicts use newly generated B; byte-identical B retains its recorded verdict. Source commits and B hashes are recorded per request.

| Application | Before accepted / loaded | After accepted / loaded | Baseline accepted / with P |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 22/23 |
| cilium | 24/27 | 24/27 | 10/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 4/5 | 4/5 | 4/6 |
| tetragon | 49/104 | 49/104 | 49/114 |
| tracee | 52/109 | 60/114 | 62/154 |

Total 161/274 accepted; 113 refused; 41 pending; 10 generation failures. Against baseline: 16 gains and 0 losses.

`verifier-summaries.tsv` contains one-line checker verdicts, refusal instructions and processed-instruction counts. `identities.json` retains each source identity, immutable B hash, verification-tool commit and phase. `source-range-audit.json` records source changes during newly collected generations. Earlier results remain in prior receipts.

The six previously listed baseline losses now have accepted records: post-72bGZy, post-99gl2T, post-HXZjsk, post-LxrrUp, post-MopIOX and post-bbLKpz. Five changed B were freshly loaded once in this session. post-HXZjsk reuses the committed afuncm2 acceptance referenced by afuncm3; identities retain its original candidate source and dirty diff, B hash, and landed equivalent e844148e79a5ccb57668a883832d0a13f0f5bc3e. No accepted-to-refused attribution remains among loaded requests.

Next: continue the retained original generation and scheduling processes plus the supplemental two-worker generation in /workspaces/kprog-raw/acensus16/generate-extra.sh. Merge index-inputs.py --collect and acensus4-index.py with this receipt identities.json[retained]. The 41 pending requests and ten generation failures are listed in verdicts.tsv. All nine requests from acensus15 have generated B; all changed refresh B needing a verdict have one, and post-HXZjsk uses its existing committed acceptance.

This session changes receipt records only. Performance baselines remain frozen.

post-MK9IhI remains refused at B6400 after 16777217 processed instructions (checker complexity limit). Five Spark guest batches completed with ACENSUS2_GUEST_STATUS:0 and powered down. transfer-audit.json records member hashes and expected verdict sets. The retained two-worker original generator and two-worker refresh generator were supplemented with two workers, reaching six concurrent generation processes; refresh generation has now finished. Supplemental rows run in reverse request order, beyond the original active rows, and completed shared outputs are reused by the original generator.
