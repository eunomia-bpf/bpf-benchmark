# arm64 per-program census: first ENOSPC verdicts

UTC 20261203T155038Z; predecessor `kprog/results/verify-census-arm64/20261203T153746Z`.

The 325 arm64 requests with P now have 187 accepted checker verdicts, 134 refused checker verdicts and four unresolved ENOSPC loader outcomes. There are no pending generations or generation failures. The 12-02 baseline has 148 accepted: this snapshot has 39 refused-to-accepted transitions and zero accepted-to-refused transitions.

| Application | Before accepted / with P | After accepted / with P | 12-02 accepted / with P |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 22/23 |
| cilium | 24/27 | 24/27 | 10/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 5/6 | 5/6 | 4/6 |
| tetragon | 65/114 | 65/114 | 49/114 |
| tracee | 67/154 | 69/154 | 62/154 |
| total | 185/325 | 187/325 | 148/325 |

The session generated zero B and performed exactly two new stock loads, one for each request whose prior ENOSPC attempt carried no checker verdict. All 323 other loader records and all 325 B hashes and generation source records are preserved. The full log scan identifies four additional older ENOSPC records without a checker message: post-OS7OZf, post-TtXbCt, post-VIIGQX and post-xQk7Ho. verdicts.tsv records these four as load-error, retaining their prior recorded status.

post-jJuo6l / trace_filldir64: accepted, 11,101,048 processed instructions, stack 400; required log size 40,186,783 bytes. post-nDQfqY / trace_security_bpf_map: accepted, 9,890,462 processed instructions, stack 376; required log size 39,929,092 bytes. Both original B objects are unchanged. The original batch151 and batch156 loader attempts remain recorded in prior-load-errors.json and the predecessor receipt.

The previous binary SHA256 `9e2a2f824b3663bab7ceb995fb6ee0817862ff8cc9a4e8172a2d8ecb537d044e` lacks `__wrap_bpf_prog_load`; its loader allocates 16 MiB plus 4096 bytes for logs. The current binary SHA256 `3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c` includes the wrapper and reports capacity 536,870,912 bytes. The two required log sizes exceed the old capacity. loader-buffer-evidence.txt records the allocation and symbol evidence.

New-load verification-tool tree commit `2bd897813666ac8b475ef08c9d874681cc8c03e8`; verify_guest.py last-change commit `2bd897813666ac8b475ef08c9d874681cc8c03e8`; verify_b.cpp source commit `270188eed92fbcc3152e253a90ba61b86371f2b1`. The rebuilt binary and linked-library hashes are in build-identity.txt. New loads used the stock checker on spark-9773; the guest powered off after both per-program records were written.

verdicts.tsv records each retained B source start/end commit, source diffs, B hash, checker message, B index, processed instructions, stack, verification-tool identity and log. Generation start/end differ for 131 retained B; those original intervals remain unchanged. The predecessor source-range-audit.json covers its 23 newly added intervals. identities.json preserves all 325 generation records and original loader identities, plus the two new load identities. input-identity.json and transfer-audit.json establish unchanged original B/proof/native/map inputs and the exact transferred loader. new-load-records.tar.gz retains the two new verdict JSON files, logs, guest shutdown log and collection records. All earlier records remain at the predecessor paths.

vlog-summary.tsv is the first view of all 325 logs. transitions.tsv lists the 39 baseline gains. No accepted-to-refused program requires bisection.

Next: resolve the four older ENOSPC attempts without checker verdicts, then group all checker refusals for the next single-problem tasks. This census reports the retained source commit per B and does not regenerate existing translations to a new shared source revision.
