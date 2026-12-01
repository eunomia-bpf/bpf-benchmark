# x86 per-program verification, 2026-12-01

Image `sha256:706d57ffb42ecdea25925e906f19739fd96c5fd54fcab83b41bb826e15960d65`; source/build details in `image-receipt.json` and `image-acceptance.json`. All112 native P objects match the original producer used by d295. All119 staged P files match the retained manifest and stay unchanged before/after rebuild. Saved export is a regular file; all419 managed payload hashes verified.

Direct frozen `make check CPUS=16-19`; job `260833`; raw `/var/tmp/kprog-tmp/x86verify/check`. Default all6 apps, one10s sample each, stats on. CPUs0-7 and timing untouched.

Snapshot 2026-12-01T02:16:16.201299+00:00; job present: True. Totals below count emitted verdicts only.

| App | Passed / emitted verdicts | Requests without verdict | State | Failure classes by last verifier line |
|---|---:|---:|---|---|
| otel | 1 / 14 | 0 | completed | scalar provenance: 5; unbounded memory/arithmetic: 5; modified context pointer: 2; stack access: 1 |
| bcc | 8 / 25 | 0 | completed | modified context pointer: 14; scalar provenance: 3 |
| cilium | 13 / 60 | 1 | completed | packet bounds: 47 |
| tetragon | 0 / 22 | 1 | running | stack access: 7; scalar provenance: 6; modified context pointer: 5; unknown helper: 2; B generation: compiler stack limit: 1; verifier complexity: 1 |
| tracee | 0 / 0 | 0 | not started | none observed |
| katran | 0 / 0 | 0 | not started | none observed |

Full per-program verdicts: `verdicts.json.gz`; compact rows: `programs.tsv`; exact last-line tallies: `summary.json`; lossless captured shim/entry/result logs: `check-logs.tar.gz`, with SHA256 inventory in `log-manifest.json`. A running app may have an incomplete final log record; parse errors are recorded, not counted as verdicts.

Producer-source caveat: an active ARM worker edited shared `native_link/src/main.rs` during the build (`concurrent-arm-source.diff`). The linker executable and all other captured producer files stayed unchanged. The build controller retained its strict source-assertion failure; independent saved-image inspection established payload acceptance. No production source or frozen framework was edited by this task. Pending request metadata/command logs are in the log archive and summary; large MIR/B artifacts remain raw. Completed large runs were moved losslessly under /var/tmp/kprog-tmp/x86verify/corpus-results with canonical symlinks; see raw-relocation.json.
