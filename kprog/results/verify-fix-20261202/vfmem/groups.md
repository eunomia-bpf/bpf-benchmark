# Verify-separate groups

| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |
|---|---:|---:|---:|---:|
| tracee | 17 / 167 | 0 | 2 | 17 |
| total | 17 / 167 | 0 | 2 | 17 |

## Refusal groups by verifier error line

- 72 x `RN invalid mem access 'scalar'` (tracee 72)
  - example tracee `trace_security_bpf` (x86_kvm_corpus_20261201_143829_608812-post-039emL): B instruction `19769: (61) r3 = *(u32 *)(r4 +0)`
- 53 x `math between map_value pointer and register with unbounded min value is not allowed` (tracee 53)
  - example tracee `trace_security_file_ioctl` (x86_kvm_corpus_20261201_143829_608812-post-1JRXvY): B instruction `9740: (1f) r3 -= r4`
- 15 x `RN tried to subtract pointer from scalar` (tracee 15)
  - example tracee `tracepoint__cgroup__cgroup_attach_task` (x86_kvm_corpus_20261201_143829_608812-post-6ZvgvX): B instruction `6950: (1f) r7 -= r6`
- 4 x `RN type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_` (tracee 4)
  - example tracee `trace_security_socket_listen` (x86_kvm_corpus_20261201_143829_608812-post-BGAWas): B instruction `2012: (85) call bpf_map_lookup_elem#1`
- 2 x `access beyond struct (anon) at off N size N` (tracee 2)
  - example tracee `cgroup_skb_ingress` (x86_kvm_corpus_20261201_143829_608812-post-Kz5ys3): B instruction `38: (79) r1 = *(u64 *)(r1 +0)`
- 2 x `dereference of modified ctx ptr RN off=N disallowed` (tracee 2)
  - example tracee `trace_do_sigaction` (x86_kvm_corpus_20261201_143829_608812-post-hA2pHC): B instruction `6585: (79) r3 = *(u64 *)(r5 +0)`
- 1 x `RN min value is outside of the allowed memory range` (tracee 1)
  - example tracee `lkm_seeker_proc_tail` (x86_kvm_corpus_20261201_143829_608812-post-Sx01ES): B instruction `219: (71) r5 = *(u8 *)(r5 +0)`
- 1 x `RN type=scalar expected=ctx` (tracee 1)
  - example tracee `lsm_file_open_test` (x86_kvm_corpus_20261201_143829_608812-post-nsrlzF): B instruction `5319: (85) call bpf_get_stackid#27`
