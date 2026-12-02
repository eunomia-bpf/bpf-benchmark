# Verify-separate groups

| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |
|---|---:|---:|---:|---:|
| bcc | 22 / 23 | 0 | 0 | 22 |
| total | 22 / 23 | 0 | 0 | 22 |

## Refusal groups by verifier error line

- 1 x `invalid bpf_context access off=N size=N` (bcc 1)
  - example bcc `block_rq_insert` (arm64_qemu_corpus_19700101_000002_938509-post-bjjUyD): B instruction `130: (79) r9 = *(u64 *)(r1 +8)`
