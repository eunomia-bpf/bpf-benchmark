# Five x86 regression introducing commits

The whole bisection step is complete. Every request was generated once and loaded once at each point using verification utility c6db3ef927932077af2c9cbe7b9507c483d222f9. All five are accepted at 4f5d3f461ed3bd84e105f6a0ef2f79b5fd26102c and refused at 0dfb182f7433a8621e0c722b020c5a6f2a2f02e1. The latter introduces all five regressions. The relevant x86 generator, stock-path, generated formal support, trusted service, shared shaping and runner source at 4f5d3f461e equal those at 0dfb182f74's parent 8006935dbe6c2253a037cfc608a7c00759b9eb23. introducing-change.patch contains the two-file x86 production difference.

| Application, named requests only | Accepted / loaded at 4f5d3f461e | Accepted / loaded at 0dfb182f74 |
|---|---:|---:|
| Katran | 1/1 | 0/1 |
| OTel | 4/4 | 0/4 |
| Total | 5/5 | 0/5 |

| Request | New probe-read B index | Native P stack reload | Refusing B index | Processed before / after |
|---|---:|---|---:|---:|
| post-nviD7W | 20085 | 0x9bb: mov r9,[rsp+0x50] | 20095, packet byte load | 1385626 / 4757 |
| post-VDKo39 | 19814 | 0x8a6: mov r15,[rsp+0x98] | 19231, bpf_probe_read_user | 165763 / 6848 |
| post-dvpaJS | 476 | 0x14e: mov r13,[rsp+0x50] | 5963, bpf_tail_call | 455929 / 331 |
| post-xJn0TD | 1202 | 0x1f3: mov r15,[rsp+0x60] | 15405, bpf_tail_call | 23049 / 358 |
| post-zTl1tu | 2378 | 0xd54: mov rdi,[rsp+0x60] | 3906, u64 store | 481638 / 7982 |

The inserted x86_sim_inline_fault_load tests the base register's scalar tag. RSP is represented as a scalar virtual-stack offset, so these reads enter bpf_probe_read_kernel instead of the existing typed virtual-stack reload. The older X86_SIM_L_READ_RECOVERY_AT_INTO excludes base RSP, and MOV_LOAD_SELECTORS has a dedicated RSP route. The new function omits that distinction. Debug line information connects each generated C call with its B probe in cause-states.txt.

post-nviD7W: B20086 reads scalar bytes; the fault branch sets R7=0 at B20088. B20093 compares a packet pointer with scalar zero instead of a typed packet end; B20095 has range 42 for a byte at offset 42. post-VDKo39: B19817 sets R1=0, and B19231 requires a writable pointer. post-dvpaJS: B476 reaches B479, spills zero at fp-192 and reloads it at B5960 for the tail call. post-xJn0TD: B1202 reaches B1205, spills zero at fp-144 and reloads it at B15402. post-zTl1tu: B2378 reaches B2383, spills zero at fp-296 and reloads it at B3905. Each refusal follows from its recorded scalar state.

Raw run: /workspaces/kprog-raw/xregress/. points.jsonl records source identities, tool digests, B hashes, native P hashes, metadata hashes and loader paths. Per-point vlog summaries were the first log view. cause-states.txt contains short register-state and generated-source windows. The packet-bounds binary was fixed in the task worktree before generation. Two generation workers used CPUs 8-19. Sequential guests used 3 GiB, two vCPUs on CPUs 8-9 and two loader workers.

The first 4f guest omitted INNER and stopped during map creation for lru_mapping after two OTel loads completed. point-4f/guest.log preserves that setup failure. guest-complete-shapes.log records the remaining three loads with INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner. The loader skipped the two existing results. Ten B programs received ten stock-checker decisions in total.

Current-master repair is the next step. These named census decisions stay Katran 0/1 and OTel 0/4. This session changes records only. The 0800Z full census snapshot separately reported Katran 0/1 and OTel 5/14; refreshed application-wide counts belong to the coordinator census.
