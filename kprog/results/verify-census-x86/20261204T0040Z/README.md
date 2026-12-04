# x86 request census

Snapshot 2026-12-04T00:59:28.773958+00:00. The primary table covers the 385 requests accepted or refused in 1140Z. supplemental-requests.tsv preserves the other six requests. Each accepted request keeps its accepted B, source commit, verification utility commit and task receipt. source_evidence distinguishes original gen.json identities from historical source identities recovered from committed task records. A later different B keeps its separate verdict in the refresh columns. The 2250Z source snapshot had 189 accepted; its task ledger already contained 230 accepted request ids.

| Application | 12-02 | 1140Z | Before session | Accepted/total | Refresh complete | Pending generation | Pending first load |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| bcc | 19 | 24 | 25 | 25/25 | 1 | 0 | 0 |
| cilium | 33 | 57 | 59 | 59/64 | 7 | 0 | 0 |
| katran | 0 | 1 | 1 | 1/1 | 0 | 0 | 0 |
| otel | 2 | 12 | 12 | 12/14 | 2 | 0 | 0 |
| tetragon | 17 | 50 | 64 | 64/116 | 66 | 0 | 0 |
| tracee | 17 | 39 | 67 | 84/165 | 81 | 26 | 18 |
| Total | 88 | 183 | 228 | 245/385 | 157 | 26 | 18 |

First loads in this continuation: 84; {'refused': 58, 'accepted': 26}. bsame canonical comparisons retain matching B verdicts. Shared vindex lookup precedes every batch, duplicate B/context keys have one representative, and completed loads are added to the shared index. Load records retain the actual verification utility commit and binary/kernel hashes. No production changes.

accepted-B-comparisons.tsv flags 21 accepted request ids whose retained accepted B differs from the generated census B, and names a later source commit where the accepted B changed when ancestry establishes that order. A different predecessor B generated before the accepted source is recorded separately. The current_master_B column states which comparisons were generated at this session head; predecessor generations retain their own source. Requests outside the refused set retain prior generation provenance.

Both BCC regressions, post-12BpXc and post-hrK7nx, originated at 5703027559f9294c387e51a8d321792429d81815 and were fixed by 9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3. The 25-request BCC generation/load batch and bisection are in kprog/results/verify-tasks/xcensus6/README.md and points.jsonl.

post-JnVyYp: source 10bc606d7d8e499568df55f2004dc3906a2ffda0 reached the 7200.1-second generation timeout in 1140Z; the earlier 0600Z attempt exceeded the configured 4096-byte BPF stack limit during llc-18 packed-MIR emission. It is recorded among the six supplemental requests.

transitions.md and transitions.tsv list gains/losses against 12-02 and 1140Z. groups.md groups the selected request verdicts by first refusal; refresh-groups.md also lists each generated-B refusal, including the cases with a different retained accepted B. vlog-summary.tsv records verdict, refusing B index, checker message, and processed instructions. generation-errors.tsv preserves compiler exits and exact commands. All raw logs and retained B stay at their recorded PVC paths.
