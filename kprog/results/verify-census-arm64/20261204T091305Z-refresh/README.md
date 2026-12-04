# arm64 census refresh

Snapshot 2026-12-04T09:22:27.336517+00:00. Generation is pinned to dbab1b11742c1bbe2c18c86433da1383269231f1; verification utility source 508fd438b146880fc4b7de0b44b8087745cb7257.

The previous census accepted 200/325. Landed task receipts supply 18 additional retained acceptances. This refresh currently counts 218/325 accepted and 107 refused. 219 requests with a retained acceptance received zero generation and zero reload in this task; 1 candidate acceptance awaits landing association and remains recorded separately.

| Application | Previous census | Merged before refresh | Current |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 23/23 |
| cilium | 26/27 | 27/27 | 27/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 6/6 | 6/6 | 6/6 |
| tetragon | 66/114 | 66/114 | 66/114 |
| tracee | 78/154 | 95/154 | 95/154 |
| total | 200/325 | 218/325 | 218/325 |

Selected requests: 106. Completed generation: 3; first loads: 3; indexed verdict reuses: 0; generation errors: 0; pending: 103.

verdicts.tsv records retained and refreshed verdicts with their source and log. refresh.tsv records the pinned candidate and bsame comparison separately. transitions.tsv distinguishes imported task acceptances from refresh results. first-refusal-groups.tsv groups the current refusals. Original recorded verdicts remain in the predecessor receipt and index. audit.json binds rebased acceptance sources to their landing receipts. evidence.tar.gz retains generation identities, input hashes, Spark identities, checker logs and driver logs. The loader JSON supplies verdicts; vlog-summary.tsv supplies the first refusal, B index and processing count.

Background jobs and exact continuation are in result.md. No production or timing source changed.
