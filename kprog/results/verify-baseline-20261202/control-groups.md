# Verify-separate groups

| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |
|---|---:|---:|---:|---:|
| otel | 6 / 14 | 0 | 0 | 6 |
| tracee | 17 / 167 | 0 | 2 | 17 |
| tetragon | 17 / 117 | 0 | 1 | 17 |
| bcc | 19 / 25 | 0 | 0 | 19 |
| cilium | 33 / 64 | 0 | 0 | 33 |
| katran | 0 / 1 | 0 | 0 | 0 |
| total | 92 / 388 | 0 | 3 | 92 |

## Refusal groups by verifier error line

- 237 x `RN invalid mem access 'scalar'` (tracee 127, tetragon 67, cilium 31, otel 7, bcc 4, katran 1)
  - example otel `perf_unwind_perl` (x86_kvm_corpus_20261201_143228_292165-post-4MUfKG): B instruction `7167: (79) r4 = *(u64 *)(r1 +0)`
- 14 x `math between map_value pointer and register with unbounded min value is not allowed` (tetragon 14)
  - example tetragon `generic_kprobe_filter_arg` (x86_kvm_corpus_20261201_164031_677736-post-5K7kE9): B instruction `398: (0f) r4 += r0`
- 14 x `helper call might sleep in a non-sleepable prog` (tetragon 14)
  - example tetragon `generic_kprobe_process_event` (x86_kvm_corpus_20261201_164031_677736-post-6yvtCV): B instruction `43653: (85) call bpf_copy_from_user#148`
- 8 x `RN type=scalar expected=ctx` (tracee 5, tetragon 3)
  - example tracee `uprobe_mem_dump_trigger` (x86_kvm_corpus_20261201_143829_608812-post-71y6fh): B instruction `8536: (85) call bpf_get_stackid#27`
- 8 x `RN type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_` (tracee 8)
  - example tracee `trace_ret_register_kprobe` (x86_kvm_corpus_20261201_143829_608812-post-7t9BDI): B instruction `11234: (85) call bpf_get_current_comm#16`
- 5 x `math between map_value pointer and N is not allowed` (tracee 5)
  - example tracee `trace_ret_vfs_writev` (x86_kvm_corpus_20261201_143829_608812-post-4ZLWnI): B instruction `18324: (27) r4 *= 1000000000`
- 3 x `dereference of modified ctx ptr RN off=N disallowed` (tracee 2, bcc 1)
  - example tracee `trace_do_sigaction` (x86_kvm_corpus_20261201_143829_608812-post-hA2pHC): B instruction `6406: (79) r3 = *(u64 *)(r5 +0)`
- 2 x `access beyond struct (anon) at off N size N` (tracee 2)
  - example tracee `cgroup_skb_ingress` (x86_kvm_corpus_20261201_143829_608812-post-Kz5ys3): B instruction `38: (79) r1 = *(u64 *)(r1 +0)`
- 1 x `infinite loop detected at insn N` (otel 1)
  - example otel `perf_go_labels` (x86_kvm_corpus_20261201_143228_292165-post-VDKo39): B instruction `1405: (54) w2 &= 255`
- 1 x `RN max value is outside of the allowed memory range` (tracee 1)
  - example tracee `trace_security_bprm_check` (x86_kvm_corpus_20261201_143829_608812-post-FThtYp): B instruction `57074: (73) *(u8 *)(r1 +0) = r5`
- 1 x `The sequence of N jumps is too complex.` (tetragon 1)
  - example tetragon `execve_map_update` (x86_kvm_corpus_20261201_164031_677736-post-FxkVRC): B instruction `49: (1d) if r8 == r1 goto pc+79`
- 1 x `invalid write to stack RN off=-N size=N` (tetragon 1)
  - example tetragon `event_execve` (x86_kvm_corpus_20261201_164031_677736-post-JnVyYp): B instruction `13: (7b) *(u64 *)(r10 -520) = r0`
- 1 x `invalid bpf_context access off=N size=N` (bcc 1)
  - example bcc `block_rq_insert` (x86_kvm_corpus_20261201_171741_396360-post-MYuEid): B instruction `115: (79) r1 = *(u64 *)(r6 +8)`
