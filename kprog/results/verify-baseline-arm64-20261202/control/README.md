# Recorded-B arm64 fidelity control

All 325 requests with P have an individual stock-verifier load on the arm64 kernel: 139 accepted, 186 refused. 324/325 verdicts match check 6.

| Application | Check 6 accepted | Recorded B accepted | With P | Matches |
|---|---:|---:|---:|---:|
| bcc | 22 | 22 | 23 | 23 |
| cilium | 10 | 10 | 27 | 27 |
| katran | 1 | 1 | 1 | 1 |
| otel | 3 | 4 | 6 | 5 |
| tetragon | 49 | 49 | 114 | 114 |
| tracee | 53 | 53 | 154 | 154 |

`otel` `custom__generic` (`arm64_qemu_corpus_19700101_000003_251076-post-Zr7Phr`): check 6 records a refusal; the recorded-B control records acceptance.

`summary.json` records tool identity, kernel and binary digests, and 3 compressed logs that fail to decompress. Every raw verdict and log remains in `raw/`; `verdicts.tsv` preserves each comparison.
