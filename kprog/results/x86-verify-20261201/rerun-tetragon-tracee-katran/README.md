# x86 per-program verification, rerun of Tetragon, Tracee and Katran, 2026-12-01

Image `sha256:8e01cab36c4cb330cfe8f08d8f31ce44236e480cdb266fc1704bc21c331bb90d` rebuilt from master da3a0a1abc; image build receipt `image-receipt.json`. All 112 native P objects match the d295 producer manifest (`d295-p-hash-check.json`); all 119 staged P files unchanged across the rebuild.

Frozen `make check CPUS=16-19` limited to Tetragon, Tracee and Katran; pid `54961`; raw `/var/tmp/kprog-tmp/x86verify/check`. One 10 s sample each, stats on. Snapshot 2026-12-01T05:29:06.612353+00:00; job present: True. Totals count emitted verdicts only.

| App | Passed / emitted verdicts | Requests without verdict | State | Failure classes by last verifier line |
|---|---:|---:|---|---|
| tetragon | 0 / 5 | 1 | running | modified context pointer: 2; scalar provenance: 2; stack access: 1 |
| tracee | 0 / 0 | 0 | not started | none observed |
| katran | 0 / 0 | 0 | not started | none observed |

Full per-program verdicts: `verdicts.json.gz`; compact rows: `programs.tsv`; exact tallies: `summary.json`; captured logs: `check-logs.tar.gz`, inventory in `log-manifest.json`. Generated compiler intermediates were deleted during the run; their count and size are in `intermediates.json`.
