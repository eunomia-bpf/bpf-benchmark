# arm64 per-program census

UTC 20261203T153746Z; receipt head 83ff7ecb934bd4ca361bcb2393f05eb1029c4999; predecessor 20261203T095822Z.

All 325 arm64 requests with P have a retained loader result. This receipt adds the 29 original results in batches133-161 collected by the existing workers. The session performed zero loads and zero generation runs. The 296 predecessor identities are preserved exactly.

| Application | Before accepted / loaded | After accepted / with P | Baseline accepted / with P |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 22/23 |
| cilium | 24/27 | 24/27 | 10/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 5/6 | 5/6 | 4/6 |
| tetragon | 65/104 | 65/114 | 49/114 |
| tracee | 62/135 | 67/154 | 62/154 |

Recorded totals: 185 accepted and 140 refused out of 325 loaded requests; zero pending and zero generation failures. The 12-02 baseline has 148 accepted: 37 refused-to-accepted transitions and zero accepted-to-refused transitions. The five new accepted requests since 20261203T095822Z are post-1Pr8DN, post-l8uS7n, post-lsLPcf, post-nTe0IC and post-p4nO4I. transitions.tsv lists all baseline transitions; changes-since-095822Z.tsv lists all 29 newly resolved requests.

Two recorded refusals, post-jJuo6l and post-nDQfqY, report "No space left on device" from the load operation. Their logs record 11101048 and 9890462 processed instructions, respectively. Seven new loads report that errno; five also retain a checker refusal message. load-errors.json retains all seven messages, source/tool identities and B hashes. The 140 refused records comprise these two load errors and 138 other refusal records. These two messages do not establish a static type or range rejection.

All 29 B differ from the retained 12-02 gen-head B under bsame.py. Two also match an earlier generated object in acensus19/previous-generation, whose request had no retained census verdict. comparisons.json records every comparison. No B was loaded in this session.

Each row in verdicts.tsv retains the original source_commit, source_commit_end, source diffs, B hash, batch-recorded verification-tool commit and log. tool-provenance.tsv also records the archived guest-script and verify-b executable hashes. The batch commit identifies the recorded tool revision; the executable digest identifies the binary actually transferred. Source HEAD differs between generation start and end for 23 of the 29 requests. source-range-audit.json records these intervals and changed paths; this receipt preserves those recorded intervals. receipt_head identifies the report snapshot; the individual B source identities remain those of their original generations.

transfer-audit.json verifies 339 input archive members and the result members in 29 original batches. records.tar.gz preserves the original per-program metadata, verdicts, logs and result archives. new-verifier-summaries.tsv is the initial vlog.py view.

Next: resolve the two ENOSPC load outcomes through the verification-tool task, starting from kprog/verify/verify_b.cpp and the batch151/batch156 input identities and logs. Preserve these recorded attempts; a follow-up tool change must record its own tool commit and validation. source-range-audit.json supplies the provenance intervals for any subsequent source audit. The census collection and receipt step is complete. A complete static-checker classification has the two ENOSPC outcomes outstanding.

No accepted-to-refused program needs bisecting in this snapshot.
