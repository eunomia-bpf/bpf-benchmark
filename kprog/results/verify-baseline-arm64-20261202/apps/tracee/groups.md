# Verify-separate groups

| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |
|---|---:|---:|---:|---:|
| tracee | 62 / 154 | 0 | 15 | 53 |
| total | 62 / 154 | 0 | 15 | 53 |

## Refusal groups by verifier error line

- 44 x `RN pointer += pointer prohibited` (tracee 44)
  - example tracee `tracepoint__cgroup__cgroup_rmdir` (arm64_qemu_corpus_19700101_000002_713901-post-1P8iCQ): B instruction `4194: (0f) r2 += r1`
- 21 x `RN max value is outside of the allowed memory range` (tracee 21)
  - example tracee `trace_load_elf_phdrs` (arm64_qemu_corpus_19700101_000002_713901-post-3mXO9a): B instruction `24592: (63) *(u32 *)(r1 +0) = r2`
- 11 x `invalid write to stack RN off=-N size=N` (tracee 11)
  - example tracee `trace_ret_file_modified` (arm64_qemu_corpus_19700101_000002_713901-post-3almT5): B instruction `16097: (7b) *(u64 *)(r10 -560) = r1`
- 7 x `RN unbounded memory access, use 'var &= const' or 'if (var < const)'` (tracee 7)
  - example tracee `trace_ret_dup3` (arm64_qemu_corpus_19700101_000002_713901-post-5BycZy): B instruction `16184: (85) call bpf_probe_read_user#112`
- 5 x `BPF program is too large. Processed N insn` (tracee 5)
  - example tracee `uprobe_mem_dump_trigger` (arm64_qemu_corpus_19700101_000002_713901-post-1Pr8DN): B instruction `3371: (16) if w1 == 0x7 goto pc+13`
- 2 x `math between map_value pointer and register with unbounded min value is not allowed` (tracee 2)
  - example tracee `uprobe_seq_ops_trigger` (arm64_qemu_corpus_19700101_000002_713901-post-32eXpP): B instruction `5503: (0f) r3 += r9`
- 2 x `access beyond struct (anon) at off N size N` (tracee 2)
  - example tracee `cgroup_skb_egress` (arm64_qemu_corpus_19700101_000002_713901-post-Xpuai5): B instruction `79: (79) r1 = *(u64 *)(r0 +168)`
