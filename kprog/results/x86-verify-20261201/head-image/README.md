# x86 per-program verification on the HEAD image, 2026-12-01

Image `sha256:61acff21ea20756152282ced384140dc305adc09cf453501b44f25012baa3a6a`, rebuilt 14:2xZ from HEAD c4c0275fa3 with `build-image.py` under the image lock (`image-receipt.json`). Its packaged `trusted_service.py`, `packet_bounds_ir.cpp`, `x86_sim_inline.h` and `x86_sim_local_bpf.h` equal HEAD (`image-vs-head.json`). The 112 native P objects have executable sections equal to d295 (112 of 112); whole-file bytes equal for 8, the others differ in metadata that follows the 09:31Z x86 kernel rebuild (vmlinux BTF).

Frozen `make check`, defaults (one 10 s sample per app, stats on), one guest of 4 vCPU and 16 GB on CPUs 8-11 per app.

| App | Accepted / emitted | Run | Entry rc |
|---|---:|---|---:|
| otel | 6 / 14 | x86_kvm_corpus_20261201_143228_292165 | 0 |
| tracee | 17 / 169 | x86_kvm_corpus_20261201_143829_608812 | 0 |

Tracee refusals by verifier error line, with an example program and B instruction each: `refusal-classes-tracee.md` (127 of 152 are `R0 invalid mem access 'scalar'`). Per-program verdicts: `verdicts.json.gz`, `programs.tsv`, `summary.json`; logs: `check-logs.tar.gz`, `log-manifest.json`, `entry-check.log`; deleted compiler intermediates: `intermediates.json`.
