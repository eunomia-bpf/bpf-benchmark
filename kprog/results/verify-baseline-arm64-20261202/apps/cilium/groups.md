# Verify-separate groups

| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |
|---|---:|---:|---:|---:|
| cilium | 10 / 27 | 0 | 1 | 10 |
| total | 10 / 27 | 0 | 1 | 10 |

## Refusal groups by verifier error line

- 8 x `N: (N) *(uN *)(rN +N) = rN` (cilium 8)
  - example cilium `tail_nodeport_rev_dnat_ipv4` (arm64_qemu_corpus_19700101_000003_297251-post-1gxeTl): B instruction `2304: (07) r3 += 168`
- 4 x `RN offset is outside of the packet` (cilium 4)
  - example cilium `tail_handle_ipv4_cont` (arm64_qemu_corpus_19700101_000003_297251-post-1L7O9v): B instruction `254: (61) r7 = *(u32 *)(r1 +30)`
- 4 x `N: (Nb) *(uN *)(rN +N) = rN` (cilium 4)
  - example cilium `cil_from_host` (arm64_qemu_corpus_19700101_000003_297251-post-Jl8bn3): B instruction `360: (47) r8 |= 2`
- 1 x `RN pointer += pointer prohibited` (cilium 1)
  - example cilium `tail_handle_ipv4` (arm64_qemu_corpus_19700101_000003_297251-post-5OzNAT): B instruction `3153: (0f) r1 += r2`
