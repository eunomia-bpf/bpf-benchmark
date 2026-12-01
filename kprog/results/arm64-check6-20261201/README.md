# arm64 check 6, per-program verdicts and refusal classes, 2026-12-01

Check 6 ran the frozen arm64 entry check under KVM on spark-d5fe (06:55Z to 16:10Z) with runtime image 17e7664abd7c, loader 1b54fef9, service 765e96c1, native-link 5bfe7334, kernel Image 0977c4b2. All six apps ended rc 0. Run directories (kept as they are in `corpus/results/`): tetragon `arm64_qemu_corpus_19700101_000003_665543`, tracee `..._000002_713901`, katran `..._000004_805924`, cilium `..._000003_297251`, bcc `..._000002_938509`, otel `..._000003_251076`.

Method: `collect.py` (this directory) reads every `kprog-verdict {...}` line in each app's `*.post_rejit.log` (parser as in `x86-verify-20261201/collect.py`), takes the last verifier message of `verification_error` (the lines before `verification time`/`stack depth`/`processed N insns`) and the last instruction line before it, and counts the `kprog-verdicts/post-*` request directories that have no verdict line. Files: `programs.tsv` (one row per verdict: group, side, B instruction, last verifier message, evidence directory), `summary.json` (per app counts, group totals, one example per group).

## Per app

| App | Accepted / verdicts | Requests (dirs) | Requests without verdict | Refused groups |
|---|---:|---:|---:|---|
| Tetragon | 49 / 114 | 115 | 1 (`post-zI4Shd`: metadata and source only, no generation log) | B frame >512: 33, jumps too complex: 16, unbounded map-value index: 16 |
| Tracee | 53 / 169 | 169 | 0 | pointer += pointer: 43, map-value offset beyond size: 32, clang killed: 15, B frame >512: 10, unbounded helper size: 7, too large: 5, unbounded index: 2, beyond typed struct: 2 |
| Katran | 1 / 1 | 1 | 0 | none |
| Cilium | 10 / 27 | 28 | 1 (`post-m1Ugyx`: metadata and source only) | store through trusted kernel pointer: 12, packet without range check: 4, pointer += pointer: 1 |
| BCC | 22 / 23 | 23 | 0 | context argument beyond attach point: 1 |
| OTel | 3 / 13 | 13 | 0 | clang killed: 7, unbounded index: 2, no verifier message: 1 |
| Total | 138 / 347 | 349 | 2 | |

## Refusal groups (first verifier error), side and one example

Side: B = B loses a fact P has or cannot express what P does; P = the native program itself does the access. Side labels come from the verifier log and the B instruction; per-program P and source inspection was done for none of them, so the labels are the reading of the verifier line, not a confirmed trace.

| # | Group | n | Side | Example (B instruction, verifier message) |
|---|---|---:|---|---|
| 1 | pointer += pointer: B adds the stack-arena map value to a register holding a ctx or map pointer | 44 | B | tracee `sys_enter_submit` post-3Uazo3: `1797: r1 += r2` with R1=ctx, R2=map_value(.bss.kprog_stac); `R1 pointer += pointer prohibited`. Cilium `tail_handle_ipv4*` post-5OzNAT: `3153: r1 += r2` with R1=map_ptr(cilium_ct_any4_). |
| 2 | B frame above 512 bytes | 43 | B | tetragon `event_execve` post-vSeBHs: `94: *(u64 *)(r10 -848) = r0`, `invalid write to stack R10 off=-848 size=8`. Same class as x86 group 4. |
| 3 | map-value offset beyond value size | 32 | B | tracee `sys_dup_exit_tail` post-78SScU: `12781: *(u8 *)(r2 +0) = r3`, event_data_map value 32536, `off=65672`; the offset register is a 16-bit mask result (0..0xffff) added to the map value, so a bound the source had is not in B. |
| 4 | unbounded map-value index | 20 | B | tetragon `generic_kprobe_*` post-xz4GBL: `5181: r1 += r3`, R1=map_value(filter_map, vs=4096); `math between map_value pointer and register with unbounded min value`. |
| 5 | clang frontend killed (SIGKILL) during B generation | 22 | B (compiler) | tracee `syscall__execve` post-Lm0pa5, otel `perf_unwind_native_stack` post-BTnqbT: `clang ... -emit-llvm` died with SIGKILL; no B instruction. |
| 6 | jump sequence too complex (65537 jumps) | 16 | B (path count) | tetragon `execve_send` post-Z9ztjU: `2735: if r1 == 0x90 goto pc+1`, header errno ENOSPC/EINVAL. |
| 7 | store through trusted kernel pointer | 12 | P | cilium `tail_handle_ipv4*` post-hpfhLs: `904: r1 += 168` (R1=trusted_ptr_sk_buff), `906: *(u32 *)(r1 +0) = r2`, `only read is supported`; P stores into the kernel sk_buff after `bpf_cast_to_kern_ctx`. |
| 8 | unbounded size argument to bpf_probe_read_user | 7 | B | tracee `trace_ret_ptrace` post-hy9rXv: `16186: call bpf_probe_read_user#112`, `R2 unbounded memory access`. |
| 9 | program too large (16777217 insns processed) | 5 | B (path count) | tracee `lkm_seeker_new_mod` post-tEHD9B: `3051: goto pc+19`. |
| 10 | packet access without range check | 4 | P | cilium post-1L7O9v: `254: r7 = *(u32 *)(r1 +30)`, `invalid access to packet, off=30 size=4, R1(id=0,off=30,r=0)`; P reads the packet with no data_end check. |
| 11 | load beyond the typed kernel struct | 2 | P | tracee `cgroup_skb_ingress` post-l4q9XW: `79: r1 = *(u64 *)(r0 +168)`, `access beyond struct (anon) at off 0 size 8`. |
| 12 | context argument beyond the attach point's arguments | 1 | P | bcc `block_rq_insert` post-bjjUyD: `130: r9 = *(u64 *)(r1 +8)`, `func 'block_rq_insert' doesn't have 2-th argument`; P reads argument 2 that this kernel's tracepoint does not have. |
| 13 | no verifier message after verification (EINVAL, 7787 insns processed) | 1 | ? | otel `custom__generic` post-Zr7Phr. |

Of the 209 refusals: B side 189, P side 19 (groups 7, 10, 11, 12), unknown 1. 138 accepted + 209 refused = 347 verdicts; 349 request directories, 2 without verdict. Groups 1 and 2 add up across apps (44 = 43 tracee + 1 cilium; 43 = 33 tetragon + 10 tracee).

Header errnos of `service simulator verification failed` are the loader's errno for the load (EACCES for most rejects, ENOSPC for logs of 0.2 to 1.1 million processed insns, EINVAL, E2BIG for the 16777217 limit), not a separate refusal class.

## Comparison with earlier arm64 checks

- 2026-11-27 checks (`arm64-checked-corpus-20261127/README.md` and `refusals.tsv`): BCC 11/23 stock accepted, Tetragon 10/85, Tracee 2/11, Cilium 3/17 (last run) and 8 refused in the first run, OTel 1 accepted of 8 generated. Check 6: BCC 22/23, Tetragon 49/114, Tracee 53/169, Cilium 10/27, OTel 3/13, Katran 1/1. Accepted rose from 27 to 138 in the five apps listed there, and the number of verdicts rose from 144 to 346 (check 6 generated B for programs that earlier failed before B generation).
- 2026-11-27 refusal families (117 refusals): scalar-memory 63, stack bounds 25, infinite-loop 11, packet bounds 11, read-only store 3, modified ctx 1. Check 6 has no scalar-memory refusal, no modified-context refusal and no infinite-loop refusal; stack-frame refusals are 43 (25 before), packet bounds 4 (11), read-only store 12 (3), and new groups are pointer += pointer (44), map-value offset (32), unbounded index (20), complexity (21), clang killed (22).
- `arm64-units-20261201` generated B for 56 unique (P, entry, context) requests (cilium 27, bcc 23, otel 6) without running the verifier, so it has no verdicts to compare; its request set is the cilium/bcc/otel part of check 6.
- x86 (`x86-verify-20261201`, BCC 8/25, Tetragon 0/37): arm64 BCC accepts 22/23 and Tetragon 49/114; x86 groups "modified ctx pointer", "plain load from scalar" and "return-address dispatch" do not appear on arm64, and frame >512 and jump-complexity appear on both.
