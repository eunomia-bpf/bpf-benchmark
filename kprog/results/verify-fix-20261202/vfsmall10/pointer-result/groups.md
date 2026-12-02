# Verify-separate groups

| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |
|---|---:|---:|---:|---:|
| tracee | 0 / 1 | 0 | 0 | 0 |
| total | 0 / 1 | 0 | 0 | 0 |

## Refusal groups by verifier error line

- 1 x `invalid write to stack RN off=-N size=N` (tracee 1)
  - example tracee `kernel_write_magic_return` (x86_kvm_corpus_20261201_143829_608812-post-MtIuQx): B instruction `6511: (7b) *(u64 *)(r10 -520) = r6`
