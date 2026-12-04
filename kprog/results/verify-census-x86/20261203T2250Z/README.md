# x86 per-program census refresh

Comparison snapshot 2026-12-04T00:12:16.859161+00:00; process snapshot 2026-12-04T00:12:17.875869+00:00. Generation source: 7f9a0ad9e883338a86037bd914f8a893b7a87c45. Predecessor generated B keep their own source 40a2a9f26fa0c5937e1352c1abcd7f71e82f3fa4. Each row names the generated B source, the loaded B source, the verification utility commit, and its task receipt.

| Application | 12-02 accepted | 1140Z accepted | 2231Z accepted | Accepted/loaded | Refresh complete/selected | Pending generation | Pending first load |
|---|---:|---:|---:|---:|---:|---:|---:|
| bcc | 19 | 24 | 25 | 25/25 | 1/1 | 0 | 0 |
| cilium | 33 | 57 | 59 | 59/64 | 7/7 | 0 | 0 |
| katran | 0 | 1 | 1 | 1/1 | 0/0 | 0 | 0 |
| otel | 2 | 12 | 12 | 12/14 | 2/2 | 0 | 0 |
| tetragon | 17 | 50 | 50 | 50/116 | 54/66 | 0 | 12 |
| tracee | 17 | 39 | 41 | 42/167 | 2/126 | 65 | 58 |
| Total | 88 | 183 | 188 | 189/387 | 66/202 | 65 | 70 |

New first-load attempts: 41; outcomes: {'refused': 41}. Every candidate is compared with the newest retained B and all indexed retained B for its request using bsame.py. A matching B keeps its recorded verdict. The append-only canonical attempt ledger prevents a second load. xcensus15 adds shared vindex lookup before each batch, one representative per B/context key, add after each actual load, and retained cross-request links for duplicate keys. Retained index: 1801 object/verdict pairs; source-specific accepted ledger: 230 requests.

This is a source-specific snapshot. Pending refresh rows keep their preceding verdict and its source; refresh_state and refresh_gen_json identify the new attempt separately. task-accepted-ledger.tsv records prior accepted B separately from the new refresh.

Both BCC regressions, post-12BpXc and post-hrK7nx: introduced by 5703027559f9294c387e51a8d321792429d81815; fixed by 9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3. kprog/results/verify-tasks/xcensus6/README.md and points.jsonl retain the bisection and the all-25 BCC fix batch. Their accepted 1140Z verdicts remain recorded.

post-JnVyYp generation cause: the 1140Z attempt at 10bc606d7d8e499568df55f2004dc3906a2ffda0 timed out after 7200.1 seconds. The earlier 0600Z attempt exceeded the configured 4096-byte BPF compiler stack limit in llc-18 packed-MIR emission. These generation records remain in the earlier census receipts. It is outside this refresh of the 202 checker-refused requests.

transitions.md lists gains and losses against 12-02, 1140Z and 2231Z. groups.md lists every first refusal by application. vlog-summary.tsv contains one-line verdict, B index and processed-instruction summaries. generation-errors.tsv records each current generation failure and its last failing compiler command. generation.jsonl preserves every generation record, including the 138 missing-source failures from the predecessor worktree. loader-records.jsonl preserves each selected loader record. load-tools records identify verification source and before/after hashes. check-retained.log records reuse of an actual indexed x86 verdict with zero loads; check-gate.log records 33 candidates reduced to 31 B/context representatives. kernel-provenance.json records the retained image hash and source-checkout limits; kernel-checker.diff records the source diff against c23719abc330. Production changes: zero.
