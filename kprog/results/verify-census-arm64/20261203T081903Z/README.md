# arm64 per-program census continuation

UTC 20261203T081903Z; predecessor `20261203T080339Z`; retained raw records `/workspaces/kprog-raw/acensus2/`.

Collected 3 additional original first-load verdicts. Each request retains its B source identity, B hash and verification-tool commit. Earlier verdicts and logs remain in the predecessor receipt.

| Application | Before accepted / loaded | After accepted / loaded | Baseline accepted / with P |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 22/23 |
| cilium | 24/27 | 24/27 | 10/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 4/5 | 5/6 | 4/6 |
| tetragon | 49/104 | 49/104 | 49/114 |
| tracee | 60/114 | 60/116 | 62/154 |

Total 162/277 accepted; 115 refused; 38 pending; 10 generation failures. Against baseline among loaded requests: 17 gains and 0 losses.

post-4PVpCs accepted after 3360 processed instructions. post-zxouP5 refused at B930: invalid write to stack R10 off=-528 size=8, after 912 processed instructions. post-zxoS6w refused at B18206: checker analysis limit, after 16777217 processed instructions.

The three generations each completed their recorded second attempt. source-range-audit.json records the source start/end and changed paths. transfer-audit.json verifies the three result archives against their extracted per-program records. This continuation collected existing results.

Generation PIDs 619773 and 1592132 and scheduler PID 1108493 remain active. The current scheduler writes acensus2/acensus4-schedule.log; acensus2/schedule.log contains the earlier batch051 packaging error. The current scheduler has collected batches113-115.

Next: continue index-inputs.py --collect and acensus4-index.py, merge only new original requests with this receipt identities.json[retained], and collect each first-load result once. Finish the 38 pending requests, then generate the ten recorded generation failures once at current master in a separate output directory and compare B identities before loading. Existing original and supplemental generation processes remain in place.

This receipt records census results. Production sources and performance baselines remain unchanged.
