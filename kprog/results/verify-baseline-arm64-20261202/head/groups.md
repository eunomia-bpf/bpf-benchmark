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

## Refusal groups by verifier diagnostic

- 45 x `RN pointer += pointer prohibited` (tracee 44, cilium 1)
  - example tracee `tracepoint__cgroup__cgroup_rmdir` (arm64_qemu_corpus_19700101_000002_713901-post-1P8iCQ): B instruction `4194: (0f) r2 += r1`
  - register state: `R2=map_value(map=event_data_map,ks=4,vs=32536,off=36) R3=map_value(map=event_data_map,ks=4,vs=32536,off=36)`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
- 44 x `invalid write to stack RN off=-N size=N` (tetragon 33, tracee 11)
  - example tetragon `generic_kprobe_process_event` (arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR): B instruction `0: (7b) *(u64 *)(r10 -592) = r1`
  - register state: `0: R1=ctx() R10=fp0`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
- 21 x `RN max value is outside of the allowed memory range` (tracee 21)
  - example tracee `trace_load_elf_phdrs` (arm64_qemu_corpus_19700101_000002_713901-post-3mXO9a): B instruction `24592: (63) *(u32 *)(r1 +0) = r2`
  - register state: `R2=1`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
- 20 x `math between map_value pointer and register with unbounded min value is not allowed` (tetragon 16, tracee 2, otel 2)
  - example tetragon `generic_kprobe_actions` (arm64_qemu_corpus_19700101_000003_665543-post-3zovZd): B instruction `5181: (0f) r1 += r3`
  - register state: `R1=map_value(map=filter_map,ks=4,vs=4096) R7=map_value(map=filter_map,ks=4,vs=4096)`
  - load error: `refused: service simulator verification failed before native compilation: Invalid argument`
- 16 x `The sequence of N jumps is too complex.` (tetragon 16)
  - example tetragon `generic_kprobe_process_filter` (arm64_qemu_corpus_19700101_000003_665543-post-5sOQk2): B instruction `3914: (15) if r1 == 0xd0 goto pc+1`
  - register state: `R4=1`
  - load error: `refused: service simulator verification failed before native compilation: No space left on device`
- 12 x `no verifier diagnostic` (cilium 12)
  - example cilium `tail_nodeport_rev_dnat_ipv4` (arm64_qemu_corpus_19700101_000003_297251-post-1gxeTl): B instruction `2305: (63) *(u32 *)(r3 +0) = r1`
  - register state: `R3=trusted_ptr_sk_buff(off=168)`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
- 7 x `RN unbounded memory access, use 'var &= const' or 'if (var < const)'` (tracee 7)
  - example tracee `trace_ret_dup3` (arm64_qemu_corpus_19700101_000002_713901-post-5BycZy): B instruction `16184: (85) call bpf_probe_read_user#112`
  - register state: `R3=0 R5=0`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
- 5 x `BPF program is too large. Processed N insn` (tracee 5)
  - example tracee `uprobe_mem_dump_trigger` (arm64_qemu_corpus_19700101_000002_713901-post-1Pr8DN): B instruction `3371: (16) if w1 == 0x7 goto pc+13`
  - register state: `R1=0`
  - load error: `refused: service simulator verification failed before native compilation: Argument list too long`
- 4 x `RN offset is outside of the packet` (cilium 4)
  - example cilium `tail_handle_ipv4_cont` (arm64_qemu_corpus_19700101_000003_297251-post-1L7O9v): B instruction `254: (61) r7 = *(u32 *)(r1 +30)`
  - register state: `R1=pkt(r=0) R10=fp0 fp-104=pkt(r=0)`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
- 2 x `access beyond struct (anon) at off N size N` (tracee 2)
  - example tracee `cgroup_skb_egress` (arm64_qemu_corpus_19700101_000002_713901-post-Xpuai5): B instruction `79: (79) r1 = *(u64 *)(r0 +168)`
  - register state: `R3=0 R10=fp0 fp-16=0`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
- 1 x `invalid bpf_context access off=N size=N` (bcc 1)
  - example bcc `block_rq_insert` (arm64_qemu_corpus_19700101_000002_938509-post-bjjUyD): B instruction `130: (79) r9 = *(u64 *)(r1 +8)`
  - register state: `130: R1=ctx() R2=0 R3=0 R4=0xa00000000 R5=0xa00000000 R6=map_value(map=kprog_unspec,ks=4,vs=8) R8=scalar(id=2) R9=0 R10=fp0 fp-8=0 fp-16=0xa00000000 fp-32=scalar(id=2) fp-40=scalar()`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
