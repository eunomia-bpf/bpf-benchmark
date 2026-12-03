# Verify-separate groups

| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |
|---|---:|---:|---:|---:|
| otel | 6 / 14 | 0 | 0 | 6 |
| total | 6 / 14 | 0 | 0 | 6 |

## Refusal groups by verifier diagnostic

- 6 x `RN invalid mem access 'scalar'` (otel 6)
  - example otel `perf_unwind_perl` (x86_kvm_corpus_20261201_143228_292165-post-4MUfKG): B instruction `23495: (79) r3 = *(u64 *)(r1 +0)`
  - register state: `R7=1`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
- 2 x `math between map_value pointer and register with unbounded min value is not allowed` (otel 2)
  - example otel `perf_unwind_python` (x86_kvm_corpus_20261201_143228_292165-post-OFJ1eS): B instruction `12966: (0f) r5 += r2`
  - register state: `R2=map_value(map=py_procs,ks=4,vs=40) R10=fp0 fp-256=map_value(map=py_procs,ks=4,vs=40)`
  - load error: `refused: service simulator verification failed before native compilation: Invalid argument`
