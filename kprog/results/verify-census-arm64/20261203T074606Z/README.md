# arm64 per-program census continuation

UTC 20261203T074606Z; predecessor `20261203T070959Z`; retained raw records `/workspaces/kprog-raw/acensus2/`; refresh records `/workspaces/kprog-raw/acensus15`.

Collected 6 additional original first-load results. Refreshed verdicts use newly generated B; byte-identical B retains its recorded verdict. Source commits and B hashes are recorded per request.

| Application | Before accepted / loaded | After accepted / loaded | Baseline accepted / with P |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 22/23 |
| cilium | 24/27 | 24/27 | 10/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 4/5 | 4/5 | 4/6 |
| tetragon | 49/104 | 49/104 | 49/114 |
| tracee | 50/103 | 52/109 | 62/154 |

Total 153/269 accepted; 116 refused; 46 pending; 10 generation failures. Against baseline: 16 gains and 6 losses.

`verifier-summaries.tsv` contains one-line checker verdicts, refusal instructions and processed-instruction counts. `identities.json` retains each source identity, immutable B hash, verification-tool commit and phase. `source-range-audit.json` records source changes during newly collected generations. Earlier results remain in prior receipts.

Baseline losses remain separate follow-up problems; introducing-commit attribution is pending:
- `post-72bGZy` (tracee), B source `0d5cece0c5effbb0383c691b9e9e44fe699d232f`, phase `acensus14-01-b`.
- `post-99gl2T` (tracee), B source `4835fb29d48f95eeed7bda41f8fb0b15a2daf263`, phase `acensus14-01-a`.
- `post-HXZjsk` (tracee), B source `e0c678616dc8a1dcefbd5347e945d01896bc792e`, phase `batch085`.
- `post-LxrrUp` (tracee), B source `4588f815159d898b32560d0847ce9e826dce3700`, phase `batch092`.
- `post-MopIOX` (tracee), B source `b1bd539dec4d4d4eebeb3c6779fc3a06f4734f16`, phase `batch094`.
- `post-bbLKpz` (tracee), B source `b24be55200774f3bfff704c79176df4ab20eba54`, phase `acensus14-01-b`.

Next: collect completed fresh translations with package.py; compare each B hash before loading. Regenerate source-changing cases once at stable source. Attribute only baseline losses still refused after affected-source refresh. Continue original workers and merge index-inputs.py --collect plus acensus4-index.py with this receipt identities.json[retained].

This session changes receipt records only. Performance baselines remain frozen.

Completed fresh batch `acensus15-01-a/b`: post-1VzzDW accepted, 132245 processed, stack 368; post-5FEYzJ accepted, 285443 processed, stack 344. Verification-tool commit `c6db3ef927932077af2c9cbe7b9507c483d222f9`. Both Spark guests supplied one verdict, status 0, and powered down. Four archive SHA256 values match between Sparks and Workspace; all 24 packaged input members match their recorded hashes.

Seven refresh requests remain: post-72bGZy, post-99gl2T, post-HXZjsk, post-LxrrUp, post-MK9IhI, post-MopIOX, post-bbLKpz. The retained acensus15 generation process continues with two workers. Start with `/workspaces/kprog-raw/acensus15/{generation-progress.json,package.py,collect.py,fresh-identity.json,start-load-index.json,requests.tsv}`. Package only completed unassigned translations under a new phase, compare B hashes with start-load-index.json, and load changed B once. After collecting them, use this receipt identities.json[retained] as the merge base for the next census receipt.

post-HXZjsk already has an accepted candidate result in the landed whole-word-tag task afuncm2/afuncm3 receipts; this snapshot retains its earlier census refusal until the queued fresh census translation is collected. Counts describe retained observations at their listed sources.
