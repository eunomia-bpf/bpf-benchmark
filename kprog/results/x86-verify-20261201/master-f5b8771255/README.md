# x86 per-program verification, master f5b8771255 image, finished runs, 2026-12-01

Image `sha256:c26feb21d99087aa2d1c8bc3cab018ac8510333edb5c62d085eec9f45535061e`. Image built from master f5b8771255 (receipt `image-receipt.json`). Frozen `make check`, defaults (one 10 s sample per app, stats on), one guest of 4 vCPU and 16 GB per app. Entry logs were lost in the 13:36Z container restart; states come from each run's metadata.json. Runs: tetragon x86_kvm_corpus_20261201_115630_811255, cilium 130458_865010, katran 131259_535375, bcc 131620_072640.

Snapshot 2026-12-01T14:24:41.372716+00:00. Counts are emitted verdicts.

| App | Accepted / emitted | Requests without verdict | State | Failure classes by last verifier line |
|---|---:|---:|---|---|
| otel | 0 / 0 | 0 | not run | none observed |
| bcc | 19 / 25 | 0 | completed (suite status completed) | scalar provenance: 5; modified context pointer: 1 |
| cilium | 42 / 57 | 1 | completed (suite status completed) | scalar provenance: 15 |
| tetragon | 16 / 114 | 1 | completed (suite status completed) | scalar provenance: 49; stack access: 47; B generation: compiler stack limit: 1; verifier complexity: 1 |
| tracee | 0 / 0 | 0 | not run | none observed |
| katran | 0 / 1 | 0 | completed (suite status completed) | scalar provenance: 1 |

Files: `verdicts.json.gz` (per-program verdicts), `programs.tsv`, `summary.json`, `check-logs.tar.gz` with `log-manifest.json`.
