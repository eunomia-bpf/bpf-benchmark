# Verify-separate groups

| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |
|---|---:|---:|---:|---:|
| tetragon | 49 / 114 | 0 | 1 | 49 |
| tracee | 62 / 154 | 0 | 15 | 53 |
| katran | 1 / 1 | 0 | 0 | 1 |
| cilium | 10 / 27 | 0 | 1 | 10 |
| bcc | 22 / 23 | 0 | 0 | 22 |
| otel | 4 / 6 | 0 | 7 | 3 |
| total | 148 / 325 | 0 | 24 | 138 |

## Refusal groups by verifier error line

- 45 x `RN pointer += pointer prohibited` (tracee 44, cilium 1)
  - example tracee `tracepoint__cgroup__cgroup_rmdir` (arm64_qemu_corpus_19700101_000002_713901-post-1P8iCQ): B instruction `4194: (0f) r2 += r1`
- 44 x `invalid write to stack RN off=-N size=N` (tetragon 33, tracee 11)
  - example tetragon `generic_kprobe_process_event` (arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR): B instruction `0: (7b) *(u64 *)(r10 -592) = r1`
- 21 x `RN max value is outside of the allowed memory range` (tracee 21)
  - example tracee `trace_load_elf_phdrs` (arm64_qemu_corpus_19700101_000002_713901-post-3mXO9a): B instruction `24592: (63) *(u32 *)(r1 +0) = r2`
- 20 x `math between map_value pointer and register with unbounded min value is not allowed` (tetragon 16, tracee 2, otel 2)
  - example tetragon `generic_kprobe_actions` (arm64_qemu_corpus_19700101_000003_665543-post-3zovZd): B instruction `5181: (0f) r1 += r3`
- 16 x `The sequence of N jumps is too complex.` (tetragon 16)
  - example tetragon `generic_kprobe_process_filter` (arm64_qemu_corpus_19700101_000003_665543-post-5sOQk2): B instruction `3914: (15) if r1 == 0xd0 goto pc+1`
- 8 x `N: (N) *(uN *)(rN +N) = rN` (cilium 8)
  - example cilium `tail_nodeport_rev_dnat_ipv4` (arm64_qemu_corpus_19700101_000003_297251-post-1gxeTl): B instruction `2304: (07) r3 += 168`
- 7 x `RN unbounded memory access, use 'var &= const' or 'if (var < const)'` (tracee 7)
  - example tracee `trace_ret_dup3` (arm64_qemu_corpus_19700101_000002_713901-post-5BycZy): B instruction `16184: (85) call bpf_probe_read_user#112`
- 5 x `BPF program is too large. Processed N insn` (tracee 5)
  - example tracee `uprobe_mem_dump_trigger` (arm64_qemu_corpus_19700101_000002_713901-post-1Pr8DN): B instruction `3371: (16) if w1 == 0x7 goto pc+13`
- 4 x `RN offset is outside of the packet` (cilium 4)
  - example cilium `tail_handle_ipv4_cont` (arm64_qemu_corpus_19700101_000003_297251-post-1L7O9v): B instruction `254: (61) r7 = *(u32 *)(r1 +30)`
- 4 x `N: (Nb) *(uN *)(rN +N) = rN` (cilium 4)
  - example cilium `cil_from_host` (arm64_qemu_corpus_19700101_000003_297251-post-Jl8bn3): B instruction `360: (47) r8 |= 2`
- 2 x `access beyond struct (anon) at off N size N` (tracee 2)
  - example tracee `cgroup_skb_egress` (arm64_qemu_corpus_19700101_000002_713901-post-Xpuai5): B instruction `79: (79) r1 = *(u64 *)(r0 +168)`
- 1 x `invalid bpf_context access off=N size=N` (bcc 1)
  - example bcc `block_rq_insert` (arm64_qemu_corpus_19700101_000002_938509-post-bjjUyD): B instruction `130: (79) r9 = *(u64 *)(r1 +8)`
