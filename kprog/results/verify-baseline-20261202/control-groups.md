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

## Refusal groups by verifier diagnostic

- 237 x `RN invalid mem access 'scalar'` (tracee 127, tetragon 67, cilium 31, otel 7, bcc 4, katran 1)
  - example otel `perf_unwind_perl` (x86_kvm_corpus_20261201_143228_292165-post-4MUfKG): B instruction `7167: (79) r4 = *(u64 *)(r1 +0)`
  - register state: `R2=1`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
- 14 x `math between map_value pointer and register with unbounded min value is not allowed` (tetragon 14)
  - example tetragon `generic_kprobe_filter_arg` (x86_kvm_corpus_20261201_164031_677736-post-5K7kE9): B instruction `398: (0f) r4 += r0`
  - register state: `R0=map_value(map=filter_map,ks=4,vs=4096) R10=fp0 fp-128=map_value(map=filter_map,ks=4,vs=4096)`
  - load error: `refused: service simulator verification failed before native compilation: Invalid argument`
- 14 x `helper call might sleep in a non-sleepable prog` (tetragon 14)
  - example tetragon `generic_kprobe_process_event` (x86_kvm_corpus_20261201_164031_677736-post-6yvtCV): B instruction `43653: (85) call bpf_copy_from_user#148`
  - register state: `R2=8`
  - load error: `refused: service simulator verification failed before native compilation: Invalid argument`
- 8 x `RN type=scalar expected=ctx` (tracee 5, tetragon 3)
  - example tracee `uprobe_mem_dump_trigger` (x86_kvm_corpus_20261201_143829_608812-post-71y6fh): B instruction `8536: (85) call bpf_get_stackid#27`
  - register state: `R3=256`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
- 8 x `RN type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_` (tracee 8)
  - example tracee `trace_ret_register_kprobe` (x86_kvm_corpus_20261201_143829_608812-post-7t9BDI): B instruction `11234: (85) call bpf_get_current_comm#16`
  - register state: `R2=16`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
- 5 x `math between map_value pointer and N is not allowed` (tracee 5)
  - example tracee `trace_ret_vfs_writev` (x86_kvm_corpus_20261201_143829_608812-post-4ZLWnI): B instruction `18324: (27) r4 *= 1000000000`
  - register state: `R8=1`
  - load error: `refused: service simulator verification failed before native compilation: Invalid argument`
- 3 x `dereference of modified ctx ptr RN off=N disallowed` (tracee 2, bcc 1)
  - example tracee `trace_do_sigaction` (x86_kvm_corpus_20261201_143829_608812-post-hA2pHC): B instruction `6406: (79) r3 = *(u64 *)(r5 +0)`
  - register state: `R5=ctx(off=96)`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
- 2 x `access beyond struct (anon) at off N size N` (tracee 2)
  - example tracee `cgroup_skb_ingress` (x86_kvm_corpus_20261201_143829_608812-post-Kz5ys3): B instruction `38: (79) r1 = *(u64 *)(r1 +0)`
  - register state: `R1=trusted_ptr_sk_buff(off=168)`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
- 1 x `infinite loop detected at insn N` (otel 1)
  - example otel `perf_go_labels` (x86_kvm_corpus_20261201_143228_292165-post-VDKo39): B instruction `1405: (54) w2 &= 255`
  - register state: `old state: R0=P-64 R1=scalar(smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff)) R2=P6 R3=scalar(smin=smin32=0,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff)) R4=map_value(map=per_cpu_records,ks=4,vs=5000,off=3970) R5=map_value(map=.bss.kprog_stac,ks=4,vs=256) R6=Pscalar(smin=smin32=0,smax=umax=smax32=umax32=9,var_off=(0x0; 0xf)) R7=map_value(map=kprog_unspec,ks=4,vs=8) R8=map_value(map=.bss.kprog_stac,ks=4,vs=256) R9=map_value(map=per_cpu_records,ks=4,vs=5000,off=3971) R10=fp0 fp-8=0 fp-16=P24576 fp-24=map_value(map=per_cpu_records,ks=4,vs=5000,off=3968) fp-32=map_value(map=per_cpu_records,ks=4,vs=5000) fp-40=scalar() fp-48=ctx() fp-56=map_value(map=per_cpu_records,ks=4,vs=5000) fp-64=6 fp-72=????P6 fp-80=map_value(map=per_cpu_records,ks=4,vs=5000,off=56) fp-88=map_value(map=per_cpu_records,ks=4,vs=5000,off=60) fp-96=map_value(map=per_cpu_records,ks=4,vs=5000,off=76)`
  - load error: `refused: service simulator verification failed before native compilation: Invalid argument`
- 1 x `RN max value is outside of the allowed memory range` (tracee 1)
  - example tracee `trace_security_bprm_check` (x86_kvm_corpus_20261201_143829_608812-post-FThtYp): B instruction `57074: (73) *(u8 *)(r1 +0) = r5`
  - register state: `R8=6`
  - load error: `refused: service simulator verification failed before native compilation: No space left on device`
- 1 x `The sequence of N jumps is too complex.` (tetragon 1)
  - example tetragon `execve_map_update` (x86_kvm_corpus_20261201_164031_677736-post-FxkVRC): B instruction `49: (1d) if r8 == r1 goto pc+79`
  - register state: `R6=map_value(map=execve_map_upda,ks=4,vs=131080,off=0x1555c)`
  - load error: `refused: service simulator verification failed before native compilation: No space left on device`
- 1 x `invalid write to stack RN off=-N size=N` (tetragon 1)
  - example tetragon `event_execve` (x86_kvm_corpus_20261201_164031_677736-post-JnVyYp): B instruction `13: (7b) *(u64 *)(r10 -520) = r0`
  - register state: `R0=0 R10=fp0 fp-512=0`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
- 1 x `invalid bpf_context access off=N size=N` (bcc 1)
  - example bcc `block_rq_insert` (x86_kvm_corpus_20261201_171741_396360-post-MYuEid): B instruction `115: (79) r1 = *(u64 *)(r6 +8)`
  - register state: `R1=0`
  - load error: `refused: service simulator verification failed before native compilation: Permission denied`
