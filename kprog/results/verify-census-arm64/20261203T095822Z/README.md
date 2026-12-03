# arm64 per-program census continuation

UTC 20261203T095822Z; predecessor 20261203T083117Z; retained raw records /workspaces/kprog-raw/acensus2/.

Imported 15 original first-load verdicts and the sixteen accepted copy-operation results from atetcopy25. Each copy B differs from its retained census B under bsame.py. The three tested source hashes match landed commit 9feee66f5c. Original source commits and source diffs remain recorded per program. Earlier identities of the sixteen requests remain in replaced-identities.json.

| Application | Before accepted / loaded | After accepted / loaded | Baseline accepted / with P |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 22/23 |
| cilium | 24/27 | 24/27 | 10/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 5/6 | 5/6 | 4/6 |
| tetragon | 49/104 | 65/104 | 49/114 |
| tracee | 61/120 | 62/135 | 62/154 |

Total 180/296 accepted; 116 refused; 19 pending; 10 generation failures. Against baseline among loaded requests: 33 gains and 0 losses.

new-verifier-summaries.tsv records the request verdict, checker message, B instruction index and processed instruction count. transfer-audit.json records verified input and result archives. identities.json records each B hash, source identity and verification-tool commit.

Obsolete generation workers were ended by their exact PIDs; stopped-processes.json preserves their commands. After collection of the retained results, requests.tsv contains 29 requests without a verdict. Fresh generation runs with one worker on lab CPUs 8-19. The publisher preserves preceding generation records and publishes successful fresh B to the retained scheduler. The existing Spark workers continue their per-program stock-verifier loads.

Next: poll /workspaces/kprog-raw/acensus19/generate.log, publish.log and published.jsonl. Run acensus2/index-inputs.py --collect and acensus4-index.py; merge only request keys absent from this receipt identities.json[retained]. Keep the sixteen imported identities. Record each new generation failure with its source commit. Complete the remaining request batch and report the per-application totals.

This receipt records per-program verification.

A later resource check recorded 8096.99609375 MiB for the two-worker process tree. resource-restart.json records its exact PIDs; unfinished generation was restarted with one worker. The existing publisher and load scheduler continue.
