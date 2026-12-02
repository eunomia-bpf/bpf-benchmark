# Verify-separate groups

| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |
|---|---:|---:|---:|---:|
| katran | 0 / 1 | 0 | 0 | 0 |
| total | 0 / 1 | 0 | 0 | 0 |

## Refusal groups by verifier diagnostic

- 1 x `RN pointer arithmetic on pkt_end prohibited` (katran 1)
  - example katran `balancer_ingress` (x86_kvm_corpus_20261201_131259_535375-post-nviD7W): B instruction `3019: (0f) r2 += r1`
  - register state: `R2=0`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
