# Verify-separate groups

| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |
|---|---:|---:|---:|---:|
| otel | 2 / 14 | 0 | 0 | 6 |
| tracee | 17 / 167 | 0 | 2 | 17 |
| tetragon | 17 / 117 | 0 | 1 | 17 |
| bcc | 19 / 25 | 0 | 0 | 19 |
| cilium | 33 / 64 | 0 | 0 | 33 |
| katran | 0 / 1 | 0 | 0 | 0 |
| total | 88 / 388 | 0 | 3 | 92 |

## Refusal groups by verifier error line

- 144 x `RN invalid mem access 'scalar'` (tracee 53, tetragon 48, cilium 31, otel 7, bcc 4, katran 1)
  - example otel `perf_unwind_python` (x86_kvm_corpus_20261201_143228_292165-post-OFJ1eS): B instruction `4127: (7b) *(u64 *)(r4 +0) = r1`
- 89 x `RN min value is outside of the allowed memory range` (tracee 89)
  - example tracee `trace_security_bpf` (x86_kvm_corpus_20261201_143829_608812-post-039emL): B instruction `1038: (79) r1 = *(u64 *)(r1 +0)`
- 39 x `math between map_value pointer and register with unbounded min value is not allowed` (tetragon 36, tracee 3)
  - example tracee `uprobe__features_fallback_minimal_tailcall` (x86_kvm_corpus_20261201_143829_608812-post-5SyFnl): B instruction `582: (1f) r3 -= r5`
- 14 x `helper call might sleep in a non-sleepable prog` (tetragon 14)
  - example tetragon `generic_kprobe_process_event` (x86_kvm_corpus_20261201_164031_677736-post-6yvtCV): B instruction `43619: (85) call bpf_copy_from_user#148`
- 4 x `RN type=scalar expected=ctx` (otel 4)
  - example otel `perf_unwind_perl` (x86_kvm_corpus_20261201_143228_292165-post-4MUfKG): B instruction `20909: (85) call bpf_tail_call#12`
- 3 x `RN tried to subtract pointer from scalar` (tracee 3)
  - example tracee `trace_ret_vfs_read_tail` (x86_kvm_corpus_20261201_143829_608812-post-LYc4yz): B instruction `8595: (1f) r5 -= r2`
- 2 x `access beyond struct (anon) at off N size N` (tracee 2)
  - example tracee `cgroup_skb_ingress` (x86_kvm_corpus_20261201_143829_608812-post-Kz5ys3): B instruction `38: (79) r1 = *(u64 *)(r1 +0)`
- 1 x `infinite loop detected at insn N` (otel 1)
  - example otel `perf_go_labels` (x86_kvm_corpus_20261201_143228_292165-post-VDKo39): B instruction `1387: (54) w2 &= 255`
- 1 x `The sequence of N jumps is too complex.` (tetragon 1)
  - example tetragon `execve_map_update` (x86_kvm_corpus_20261201_164031_677736-post-FxkVRC): B instruction `49: (1d) if r8 == r1 goto pc+79`
- 1 x `invalid write to stack RN off=-N size=N` (tetragon 1)
  - example tetragon `event_execve` (x86_kvm_corpus_20261201_164031_677736-post-JnVyYp): B instruction `11: (7b) *(u64 *)(r10 -536) = r0`
- 1 x `dereference of modified ctx ptr RN off=N disallowed` (bcc 1)
  - example bcc `inet_sock_set_state` (x86_kvm_corpus_20261201_171741_396360-post-AgV8jz): B instruction `51: (69) r2 = *(u16 *)(r2 +0)`
- 1 x `invalid bpf_context access off=N size=N` (bcc 1)
  - example bcc `block_rq_insert` (x86_kvm_corpus_20261201_171741_396360-post-MYuEid): B instruction `115: (79) r1 = *(u64 *)(r6 +8)`
