# arm64 per-program census continuation

UTC 20261203T083117Z; predecessor 20261203T081903Z; retained raw records /workspaces/kprog-raw/acensus2/.

Collected 4 additional original first-load verdicts. Each request retains its B source identity, B hash and verification-tool commit. Earlier records remain preserved.

| Application | Before accepted / loaded | After accepted / loaded | Baseline accepted / with P |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 22/23 |
| cilium | 24/27 | 24/27 | 10/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 5/6 | 5/6 | 4/6 |
| tetragon | 49/104 | 49/104 | 49/114 |
| tracee | 60/116 | 61/120 | 62/154 |

Total 163/281 accepted; 118 refused; 34 pending; 10 generation failures. Against baseline among loaded requests: 17 gains and 0 losses.

new-verifier-summaries.tsv records each newly collected request verdict, refusal, B instruction index and processed instruction count. source-range-audit.json records source start/end and changed paths; transfer-audit.json records input and result archives.

Ten earlier generation failures have a queued fresh generation in /workspaces/kprog-raw/acensus18/gen. generate.sh waits for retained supplemental generator PID 1592132 to exit, then runs two workers. Publisher PID 1644359 preserves the earlier failure directory and publishes each completed generated B to the retained first-load scheduler. retry-progress.json records the retry state at this snapshot. Existing generation and loading workers continue.

Next: poll acensus18/generate.log and publish.log, collect the retained first-load batches using acensus2/index-inputs.py --collect and acensus4-index.py, and merge only request keys absent from this receipt identities.json[retained]. Preserve earlier verdicts. The ten retry records remain in acensus18/gen; failed attempts and their sources remain in previous-generation. Publish/collect each newly generated B once.

This receipt records per-program verification.

At 2026-12-03T08:32:41.200222+00:00, the retained generation and queued retry process groups used 8193108 KiB RSS. Retry generation had not started; its wrapper waits for supplemental generator PID 1592132 under the task's shared resource limit.
