# arm64 per-program census: complete checker classification

Receipt started at 20261203T155038Z; completed after collecting six first checker verdicts from retained ENOSPC attempts. Predecessor: kprog/results/verify-census-arm64/20261203T153746Z/ (759b388857). The first two results were committed as b50886296472bcece7ccb1dc79b4445a51ae74e8.

All 325 arm64 requests with P have a checker verdict: 191 accepted and 134 refused. There are zero pending requests, generation failures or unresolved loader errors. Against the 12-02 baseline, there are 43 refused-to-accepted transitions and zero accepted-to-refused transitions.

| Application | Before accepted / with P | After accepted / with P | 12-02 accepted / with P |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 22/23 |
| cilium | 24/27 | 24/27 | 10/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 5/6 | 5/6 | 4/6 |
| tetragon | 65/114 | 65/114 | 49/114 |
| tracee | 67/154 | 73/154 | 62/154 |
| total | 185/325 | 191/325 | 148/325 |

The session generated zero B and performed six new stock loads: the two requests named in the handoff and four additional older ENOSPC records found by the full log scan. Each of these original attempts had no checker refusal message. Each unchanged B was loaded once with the current verification utility and accepted. The remaining 319 decisions were retained. The original attempts, logs, B hashes and generation-source records remain recorded.

| Request | Original phase | Processed instructions | Stack | Required log bytes |
|---|---|---:|---:|---:|
| post-OS7OZf | batch012 | 472493 | 104+0 | 19812016 |
| post-TtXbCt | batch108 | 8413151 | 424 | 45993696 |
| post-VIIGQX | batch109 | 6772706 | 384 | 37913665 |
| post-jJuo6l | batch151 | 11101048 | 400 | 40186783 |
| post-nDQfqY | batch156 | 9890462 | 376 | 39929092 |
| post-xQk7Ho | batch012 | 472453 | 104+0 | 19811443 |

Both original batch151/batch156 loads used verify-b SHA256 9e2a2f824b3663bab7ceb995fb6ee0817862ff8cc9a4e8172a2d8ecb537d044e. It lacks __wrap_bpf_prog_load and uses the loader log buffer of 16 MiB plus 4096 bytes. The current binary SHA256 3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c includes the existing wrapper and reports capacity 536870912. Every required log size above exceeds the old capacity. loader-buffer-evidence.txt records the allocation and symbol evidence; input-identity.json, extra-input-identity.json and identities.json record all original batch and transferred executable identities.

All six loads used verification-tool tree commit 2bd897813666ac8b475ef08c9d874681cc8c03e8. verify_guest.py has that same last-change commit; verify_b.cpp source commit is 270188eed92fbcc3152e253a90ba61b86371f2b1. build-identity.txt records the rebuilt binary and linked-library hashes. Both Spark guests used the retained kernel image SHA256 0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265 on spark-9773 and powered off after writing their per-program records.

verdicts.tsv records all 325 requests with P, their original B source start/end commits and diffs, B hash, verifier message, B index, processed instructions, stack, utility identity and log. All 325 B hashes and all original source intervals are preserved; 131 have different generation start/end HEADs. identities.json retains the full generation records and original loader records for the six new decisions. source-range-audit.json is the unchanged predecessor audit of its 23 newly added generation intervals. The snapshot retains each B at its recorded generation source; it does not claim all translations came from a single newer master revision.

requests.tsv contains all 349 original requests, including 24 without P. counts.tsv covers the 325 with P. before.tsv preserves the predecessor counts; intermediate-counts.tsv preserves the first two accepted results and the four then-unresolved loader errors. transitions.tsv lists all 43 baseline gains; no accepted-to-refused program requires bisection.

vlog-summary.tsv was produced before inspecting refusal excerpts. groups.md and refusal-groups.tsv list all 134 checker-refused programs in 49 application/message groups, with every request listed once. The latter table provides the B index, source interval, B hash and log for each request. New verdicts and complete guest shutdown records are preserved in new-load-records.tar.gz and extra-load-records.tar.gz. Original ENOSPC attempts remain in enospace-attempts.json and the earlier raw logs. The first transfer verified 24 file identities and the second verified 38 before loading.

Next: dispatch the remaining checker problems from groups.md to single-problem tasks. Start with each request row in refusal-groups.tsv and its named log, original generation metadata in identities.json, and the B in its original batch input archive under /workspaces/kprog-raw/acensus2/. Existing accepted decisions and actual checker refusals need no confirmation load. A later generator landing can supply a changed B with its own source identity.

The census step is complete. No background job started by this task remains active.
