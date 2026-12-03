# Completed x86 per-program census receipt

Generation source: `10bc606d7d8e499568df55f2004dc3906a2ffda0`. New-load verification utility: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. Raw run: `/workspaces/kprog-raw/xcensus10/`. The 391 decisions completed at 2026-12-03T11:40Z. This receipt was assembled at 2026-12-03T12:22:54.647796+00:00.

| Application | 12-02 accepted/loaded | 0600Z accepted/loaded | 0800Z accepted/loaded | Current accepted/loaded | Generation errors | Loader errors | Without P |
|---|---:|---:|---:|---:|---:|---:|---:|
| bcc | 19/25 | 20/25 | 24/25 | 24/25 | 0 | 0 | 0 |
| cilium | 33/64 | 33/64 | 38/64 | 57/64 | 0 | 0 | 0 |
| katran | 0/1 | 1/1 | 0/1 | 1/1 | 0 | 0 | 0 |
| otel | 2/14 | 6/14 | 5/14 | 12/14 | 0 | 0 | 0 |
| tetragon | 17/117 | 19/116 | 5/7 | 50/116 | 1 | 0 | 1 |
| tracee | 17/167 | 17/167 | 0/0 | 39/165 | 0 | 2 | 2 |
| Total | 88/388 | 96/387 | 72/111 | 183/385 | 1 | 2 | 3 |

The 0800Z snapshot has 277 pending requests. Its completed outcomes are compared directly; pending outcomes remain pending in that snapshot. The current census has no pending decisions. There are 183 accepted and 202 refused checker verdicts, one generation error, two loader errors and three requests without P.

There were 317 new load attempts and 70 retained decisions. Each retained object matches the regenerated object through bsame.py canonical comparison. equivalence.tsv records both full-file hashes and the common canonical hash. verdicts.tsv records the current source and the source of the object actually loaded, generation records, utility commit, loader JSON, first checker message, B index, processed instructions and stack. generation.jsonl and loader-records.jsonl preserve the records used.

Both original BCC regressions, post-12BpXc and post-hrK7nx, were introduced by 5703027559f9294c387e51a8d321792429d81815 and repaired by 9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3. The existing bisection and all-25 BCC candidate batch are recorded in kprog/results/verify-tasks/xcensus6/README.md and points.jsonl. This census records both accepted with 6,822 processed instructions and stack 48; BCC has 24/25 accepted. No accepted-to-refused transition occurs against the 12-02 baseline, 0600Z census or 0800Z snapshot.

The Katran/OTel regressions recorded at 0800Z were introduced by 0dfb182f7433a8621e0c722b020c5a6f2a2f02e1 and repaired by f1204c09b0413a27c1fa8d799b6cd8852dec0db9. The xregress2 receipt preserves that batch. transitions.md lists all accepted/refused transitions by application.

post-JnVyYp: this generation attempt ended after 7200.1 seconds with `timeout 7200 s`, at the generation source above. Its gen.json records the timeout; no B or loader verdict was produced. The 0600Z attempt separately records llc-18 packed-MIR object emission exceeding the configured 4096-byte BPF stack limit. Both outcomes retain their source and run.

post-MbcWYu and post-xphN8u: inherited xhelparg2 loader records have status load-error and rc=-9, with no checker verdict or processed-instruction summary. Their current B matches the retained B canonically. Their actual loaded source is 8057f7356d2db4a8a41edbfcddecb10fa30836e2; verification utility c6db3ef927932077af2c9cbe7b9507c483d222f9. They remain separate loader errors. Their logs contain no explanation for rc=-9.

groups.md lists all 202 refused programs by first checker error and application, and separately lists the generation timeout and two loader errors. vlog-summary.tsv was produced with coordinator/tools/vlog.py before reading error-log excerpts.

Next: assign one refusal group from groups.md to the next single-problem task. For the remaining census blockers, start from post-JnVyYp in generation.jsonl and the two rc=-9 loader records in loader-records.jsonl; investigate the generation phase and guest process termination from retained run logs before scheduling any new load. No new accepted-to-refused bisection is indicated by these comparisons.
