# arm64 Tracee scalar-read continuation

Source and verification commit 71557c43e14ae7c46595802992a75634d07b84b3 produced three indexed refusals. Tracee named-cohort counts: accepted 0/3, refused 3/3. Application-wide totals remain with the coordinator census.

| Request | First refusing instruction | Processed | Frame |
| --- | --- | --- | --- |
| post-BYpc61 | B24906 | 16777217 | 408+0 |
| post-JKA8lH | B24906 | 16777217 | 408+0 |
| post-xKDiTz | B28790 | 16777217 | 392+0 |

Each first refusal is the checker processing limit. Objects, contexts and indexed verdicts are in /workspaces/kprog-raw/agenerr14/records.json; instruction evidence is in previous-refusals.json. The earlier helper-argument refusals remain with their earlier objects. The continuation investigates a shared scalar-read helper with context reads inlined, preserving read widths and addresses.

## Candidate continuation

Candidate d5a1d62a9f inlines context probe reads and shares scalar reads with a global helper. The production delta is +18/-6 plus one freeze row. Generation, comparison and first-load jobs are running; result.md and snapshot.json record the processes and exact next step. No new candidate verdict is claimed.
