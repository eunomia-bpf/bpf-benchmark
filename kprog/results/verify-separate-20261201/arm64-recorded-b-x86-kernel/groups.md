# Verify-separate groups

| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |
|---|---:|---:|---:|---:|
| tetragon | 35 / 114 | 0 | 1 | 49 |
| tracee | 40 / 154 | 0 | 15 | 53 |
| katran | 0 / 1 | 0 | 0 | 1 |
| cilium | 10 / 27 | 0 | 1 | 10 |
| bcc | 17 / 23 | 0 | 0 | 22 |
| otel | 3 / 6 | 0 | 7 | 3 |
| total | 105 / 325 | 0 | 24 | 138 |

## Refusal groups by verifier error line

- 97 x `RN min value is outside of the allowed memory range` (tracee 96, katran 1)
  - example tracee `tracepoint__cgroup__cgroup_rmdir` (arm64_qemu_corpus_19700101_000002_713901-post-1P8iCQ): B instruction `2112: (79) r3 = *(u64 *)(r0 +8)`
- 34 x `invalid write to stack RN off=-N size=N` (tetragon 31, tracee 3)
  - example tetragon `generic_kprobe_process_event` (arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR): B instruction `0: (7b) *(u64 *)(r10 -592) = r1`
- 18 x `invalid bpf_context access off=N size=N` (tetragon 16, tracee 1, otel 1)
  - example tetragon `generic_kprobe_setup_event` (arm64_qemu_corpus_19700101_000003_665543-post-1mwUXy): B instruction `138: (79) r0 = *(u64 *)(r1 +232)`
- 18 x `math between map_value pointer and register with unbounded min value is not allowed` (tetragon 16, otel 2)
  - example tetragon `generic_kprobe_actions` (arm64_qemu_corpus_19700101_000003_665543-post-3zovZd): B instruction `5181: (0f) r1 += r3`
- 16 x `The sequence of N jumps is too complex.` (tetragon 16)
  - example tetragon `generic_kprobe_process_filter` (arm64_qemu_corpus_19700101_000003_665543-post-5sOQk2): B instruction `3914: (15) if r1 == 0xd0 goto pc+1`
- 12 x `only read is supported` (cilium 12)
  - example cilium `tail_nodeport_rev_dnat_ipv4` (arm64_qemu_corpus_19700101_000003_297251-post-1gxeTl): B instruction `2305: (63) *(u32 *)(r3 +0) = r1`
- 7 x `RN max value is outside of the allowed memory range` (tracee 7)
  - example tracee `sched_process_exec_event_submit_tail` (arm64_qemu_corpus_19700101_000002_713901-post-LZV15h): B instruction `8481: (63) *(u32 *)(r0 +0) = r1`
- 6 x `attach_btf_id N is not a typedef` (bcc 6)
  - example bcc `sched_wakeup` (arm64_qemu_corpus_19700101_000002_938509-post-3O0HKS): B instruction ``
- 4 x `RN offset is outside of the packet` (cilium 4)
  - example cilium `tail_handle_ipv4_cont` (arm64_qemu_corpus_19700101_000003_297251-post-1L7O9v): B instruction `254: (61) r7 = *(u32 *)(r1 +30)`
- 2 x `RN pointer += pointer prohibited` (tracee 1, cilium 1)
  - example tracee `trace_ret_vfs_readv_tail` (arm64_qemu_corpus_19700101_000002_713901-post-XJuVim): B instruction `12902: (0f) r1 += r2`
- 2 x `access beyond struct (anon) at off N size N` (tracee 2)
  - example tracee `cgroup_skb_egress` (arm64_qemu_corpus_19700101_000002_713901-post-Xpuai5): B instruction `79: (79) r1 = *(u64 *)(r0 +168)`
- 1 x `attach_btf_id N points to wrong type name blk_mq_issue_direct` (tracee 1)
  - example tracee `lsm_file_open_test` (arm64_qemu_corpus_19700101_000002_713901-post-72bGZy): B instruction ``
- 1 x `RN unbounded memory access, use 'var &= const' or 'if (var < const)'` (tracee 1)
  - example tracee `trace_ret_vfs_read_tail` (arm64_qemu_corpus_19700101_000002_713901-post-DdXTqg): B instruction `12220: (85) call bpf_probe_read_user#112`
- 1 x `attach_btf_id N points to wrong type name blk_mq_free_sched_res_batch` (tracee 1)
  - example tracee `lsm_bpf_check` (arm64_qemu_corpus_19700101_000002_713901-post-qTbiH5): B instruction ``
- 1 x `BPF program is too large. Processed N insn` (tracee 1)
  - example tracee `lkm_seeker_new_mod_only_tail` (arm64_qemu_corpus_19700101_000002_713901-post-tEHD9B): B instruction `3051: (05) goto pc+19`
