# Verify-separate groups

| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |
|---|---:|---:|---:|---:|
| otel | 4 / 6 | 0 | 7 | 3 |
| total | 4 / 6 | 0 | 7 | 3 |

## Refusal groups by verifier error line

- 2 x `math between map_value pointer and register with unbounded min value is not allowed` (otel 2)
  - example otel `perf_unwind_stop` (arm64_qemu_corpus_19700101_000003_251076-post-4PVpCs): B instruction `5912: (0f) r3 += r6`
