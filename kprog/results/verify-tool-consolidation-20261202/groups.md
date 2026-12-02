# Verify-separate groups

| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |
|---|---:|---:|---:|---:|
| otel | 1 / 1 | 0 | 0 | 1 |
| katran | 0 / 1 | 0 | 0 | 0 |
| total | 1 / 2 | 0 | 0 | 1 |

## Refusal groups by verifier error line

- 1 x `RN invalid mem access 'scalar'` (katran 1)
  - example katran `balancer_ingress` (x86_kvm_corpus_20261201_131259_535375-post-nviD7W): B instruction `4185: (61) r2 = *(u32 *)(r9 +0)`
