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

- 162 x `RN invalid mem access 'scalar'` (tracee 72, tetragon 48, cilium 31, otel 6, bcc 4, katran 1)
  - example otel `perf_unwind_perl` (x86_kvm_corpus_20261201_143228_292165-post-4MUfKG): B instruction `7166: (79) r4 = *(u64 *)(r1 +0)`
- 94 x `math between map_value pointer and register with unbounded min value is not allowed` (tracee 53, tetragon 36, otel 5)
  - example otel `perf_unwind_python` (x86_kvm_corpus_20261201_143228_292165-post-OFJ1eS): B instruction `3240: (1f) r2 -= r4`
- 15 x `RN tried to subtract pointer from scalar` (tracee 15)
  - example tracee `tracepoint__cgroup__cgroup_attach_task` (x86_kvm_corpus_20261201_143829_608812-post-6ZvgvX): B instruction `6950: (1f) r7 -= r6`
- 14 x `helper call might sleep in a non-sleepable prog` (tetragon 14)
  - example tetragon `generic_kprobe_process_event` (x86_kvm_corpus_20261201_164031_677736-post-6yvtCV): B instruction `43619: (85) call bpf_copy_from_user#148`
- 4 x `RN type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_` (tracee 4)
  - example tracee `trace_security_socket_listen` (x86_kvm_corpus_20261201_143829_608812-post-BGAWas): B instruction `2012: (85) call bpf_map_lookup_elem#1`
- 3 x `dereference of modified ctx ptr RN off=N disallowed` (tracee 2, bcc 1)
  - example tracee `trace_do_sigaction` (x86_kvm_corpus_20261201_143829_608812-post-hA2pHC): B instruction `6585: (79) r3 = *(u64 *)(r5 +0)`
- 2 x `access beyond struct (anon) at off N size N` (tracee 2)
  - example tracee `cgroup_skb_ingress` (x86_kvm_corpus_20261201_143829_608812-post-Kz5ys3): B instruction `38: (79) r1 = *(u64 *)(r1 +0)`
- 1 x `infinite loop detected at insn N` (otel 1)
  - example otel `perf_go_labels` (x86_kvm_corpus_20261201_143228_292165-post-VDKo39): B instruction `1387: (54) w2 &= 255`
- 1 x `RN min value is outside of the allowed memory range` (tracee 1)
  - example tracee `lkm_seeker_proc_tail` (x86_kvm_corpus_20261201_143829_608812-post-Sx01ES): B instruction `219: (71) r5 = *(u8 *)(r5 +0)`
- 1 x `RN type=scalar expected=ctx` (tracee 1)
  - example tracee `lsm_file_open_test` (x86_kvm_corpus_20261201_143829_608812-post-nsrlzF): B instruction `5319: (85) call bpf_get_stackid#27`
- 1 x `The sequence of N jumps is too complex.` (tetragon 1)
  - example tetragon `execve_map_update` (x86_kvm_corpus_20261201_164031_677736-post-FxkVRC): B instruction `49: (1d) if r8 == r1 goto pc+79`
- 1 x `invalid write to stack RN off=-N size=N` (tetragon 1)
  - example tetragon `event_execve` (x86_kvm_corpus_20261201_164031_677736-post-JnVyYp): B instruction `11: (7b) *(u64 *)(r10 -536) = r0`
- 1 x `invalid bpf_context access off=N size=N` (bcc 1)
  - example bcc `block_rq_insert` (x86_kvm_corpus_20261201_171741_396360-post-MYuEid): B instruction `115: (79) r1 = *(u64 *)(r6 +8)`
