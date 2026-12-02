# Verify-separate groups

| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |
|---|---:|---:|---:|---:|
| otel | 6 / 14 | 0 | 0 | 6 |
| tracee | 17 / 151 | 0 | 0 | 17 |
| tetragon | 17 / 76 | 0 | 0 | 17 |
| bcc | 20 / 25 | 0 | 0 | 19 |
| cilium | 33 / 46 | 0 | 0 | 33 |
| katran | 0 / 1 | 0 | 0 | 0 |
| total | 93 / 313 | 0 | 0 | 92 |

## Refusal groups by verifier error line

- 196 x `RN invalid mem access 'scalar'` (tracee 125, tetragon 48, cilium 13, otel 7, bcc 3)
  - example otel `perf_unwind_perl` (x86_kvm_corpus_20261201_143228_292165-post-4MUfKG): B instruction `10652: (79) r1 = *(u64 *)(r1 +0)`
- 9 x `helper call might sleep in a non-sleepable prog` (tetragon 9)
  - example tetragon `generic_kprobe_process_event` (x86_kvm_corpus_20261201_164031_677736-post-6yvtCV): B instruction `47062: (85) call bpf_copy_from_user#148`
- 5 x `invalid write to stack RN off=-N size=N` (tracee 4, tetragon 1)
  - example tracee `kernel_write_magic_return` (x86_kvm_corpus_20261201_143829_608812-post-MtIuQx): B instruction `6511: (7b) *(u64 *)(r10 -520) = r6`
- 2 x `math between ctx pointer and N is not allowed` (tracee 2)
  - example tracee `trace_ret_kernel_write_tail` (x86_kvm_corpus_20261201_143829_608812-post-0Zd0KG): B instruction `41856: (27) r1 *= 1000000000`
- 2 x `access beyond struct (anon) at off N size N` (tracee 2)
  - example tracee `cgroup_skb_ingress` (x86_kvm_corpus_20261201_143829_608812-post-Kz5ys3): B instruction `42: (79) r1 = *(u64 *)(r1 +0)`
- 1 x `RN unbounded memory access, make sure to bounds check any such access` (otel 1)
  - example otel `perf_go_labels` (x86_kvm_corpus_20261201_143228_292165-post-VDKo39): B instruction `2879: (85) call bpf_probe_read_user#112`
- 1 x `RN min value is outside of the allowed memory range` (tracee 1)
  - example tracee `lkm_seeker_proc_tail` (x86_kvm_corpus_20261201_143829_608812-post-Sx01ES): B instruction `377: (71) r4 = *(u8 *)(r4 +0)`
- 1 x `The sequence of N jumps is too complex.` (tetragon 1)
  - example tetragon `execve_map_update` (x86_kvm_corpus_20261201_164031_677736-post-FxkVRC): B instruction `49: (1d) if r8 == r1 goto pc+79`
- 1 x `dereference of modified ctx ptr RN off=N disallowed` (bcc 1)
  - example bcc `inet_sock_set_state` (x86_kvm_corpus_20261201_171741_396360-post-AgV8jz): B instruction `89: (69) r2 = *(u16 *)(r2 +0)`
- 1 x `invalid bpf_context access off=N size=N` (bcc 1)
  - example bcc `block_rq_insert` (x86_kvm_corpus_20261201_171741_396360-post-MYuEid): B instruction `73: (79) r1 = *(u64 *)(r6 +8)`
- 1 x `BPF program is too large. Processed N insn` (katran 1)
  - example katran `balancer_ingress` (x86_kvm_corpus_20261201_131259_535375-post-nviD7W): B instruction `6011: (79) r1 = *(u64 *)(r10 -208)`
