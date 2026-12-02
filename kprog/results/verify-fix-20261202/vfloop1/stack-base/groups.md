# Verify-separate groups

| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |
|---|---:|---:|---:|---:|
| katran | 0 / 1 | 0 | 0 | 0 |
| total | 0 / 1 | 0 | 0 | 0 |

## Refusal groups by verifier diagnostic

- 1 x `math between map_value pointer and register with unbounded min value is not allowed` (katran 1)
  - example katran `balancer_ingress` (x86_kvm_corpus_20261201_131259_535375-post-nviD7W): B instruction `29099: (0f) r3 += r2`
  - register state: `R2=map_value(map=vip_map,ks=20,vs=8) R10=fp0 fp-288=map_value(map=vip_map,ks=20,vs=8)`
  - load error: `refused: service simulator verification failed before native compilation: Invalid argument`
