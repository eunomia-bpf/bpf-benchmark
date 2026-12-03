# x86 per-program census refresh continuation

Snapshot 2026-12-03T22:34:35.690982+00:00. This is a partial refresh of the 202 checker refusals in census 34201beeb3 (20261203T1140Z). Generation records are in /workspaces/kprog-raw/xcensus12 at source 40a2a9f26fa0c5937e1352c1abcd7f71e82f3fa4. New comparison records and this receipt are in /workspaces/kprog-raw/xcensus13.

| Application | 12-02 accepted | 1140Z accepted/loaded | Retained/new snapshot accepted/loaded | Refresh complete/selected | Pending generation | Generation failures | Pending first load |
|---|---:|---:|---:|---:|---:|---:|---:|
| bcc | 19 | 24/25 | 25/25 | 1/1 | 0 | 0 | 0 |
| cilium | 33 | 57/64 | 59/64 | 7/7 | 0 | 0 | 0 |
| katran | 0 | 1/1 | 1/1 | 0/0 | 0 | 0 | 0 |
| otel | 2 | 12/14 | 12/14 | 2/2 | 0 | 0 | 0 |
| tetragon | 17 | 50/116 | 50/116 | 13/66 | 12 | 12 | 41 |
| tracee | 17 | 39/165 | 41/167 | 0/126 | 126 | 126 | 0 |
| Total | 88 | 183/385 | 188/387 | 23/202 | 138 | 138 | 41 |

Pending refreshes carry their preceding source-specific verdict and its generation/loader provenance. They are not outcomes for the new B. verdicts.tsv separates refresh_state, refresh_source_commit and refresh_gen_json from the object and source of the recorded verdict. The snapshot is not a completed census of current master.

The retained index covers 1741 object/verdict pairs across 387 requests, including all tracked x86 task receipts and prior census receipts. Each completed generated B is compared with its newest indexed retained object and all other indexed objects for that request through bsame.py canonical digests. Twelve xcensus12 loads already performed are preserved. New loads in this continuation: 0 batches. Each pending-first-load B differs from every indexed retained B. No existing B is reloaded.

The source-specific task acceptance ledger has 229 requests with an accepted retained B. task-accepted-ledger.tsv names those objects, source commits, load utility and receipts. It is distinct from the refresh outcome table; its pending requests still need comparison against the generated current B. The accepted post-MbcWYu and post-xphN8u records from xmisc13 are incorporated directly: their generation source equals this refresh source, both are outside the selected checker refusals, and no new load is required.

Both historical BCC losses, post-12BpXc and post-hrK7nx, were introduced by 5703027559f9294c387e51a8d321792429d81815 and repaired by 9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3. xcensus6/README.md and points.jsonl retain the bisection, refusing register windows, and all-25 BCC fix batch. Their 1140Z verdicts remain accepted, processed 6822, stack 48. This continuation needs no production repair for these already resolved regressions.

post-JnVyYp retains its 1140Z generation cause: timeout after 7200.1 seconds at 10bc606d7d8e499568df55f2004dc3906a2ffda0. Its separate 0600Z attempt ended when llc-18 packed-MIR emission exceeded the configured 4096-byte BPF stack limit. Both generation records are preserved by those census receipts. It is outside the 202 checker-refused requests selected for this refresh.

transitions.md lists gains and losses against 12-02 and 1140Z. groups.md lists every retained refusal by first checker error and application. vlog-summary.tsv records the one-line summaries, B index and processed instructions before any refusal-log diagnosis. generation.jsonl and loader-records.jsonl preserve the evidence used. The three unresolved historical index references in unresolved-index.json have no retained B at their old baseline paths; each request has other retained objects indexed. They are not assigned a new load based on the missing baseline object.

The worktree TTL removal around 22:26Z ended access to the generation source while the inherited dispatcher remained active. Refresh generation-error rows retain the exact missing-file cause and preceding source-specific verdict; they are listed again in remaining-generation.tsv. No checker load was attempted for them.

Production changes: zero. Verification utility for the twelve inherited loads: 2bd897813666ac8b475ef08c9d874681cc8c03e8, with exact before/after hashes in xcensus12-load-tools-001.json. Each retained verdict keeps its original utility commit.
