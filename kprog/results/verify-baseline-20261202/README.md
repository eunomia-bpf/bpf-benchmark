# Per-program verification baseline, x86, 2026-12-02 (run 01:24Z, commit 5645855f3c)

Tool: `kprog/verify` at 5645855f3c. B objects: the 388 B generated at HEAD sources in `kprog/results/verify-separate-20261201` (generator, specializer, loader library unchanged since: no commit touches them after 58195ec653); raw B at `/workspaces/kprog-raw/verify-separate-20261201/gen/`. Loads: one x86 guest (kprog kernel, 8 vCPU, 8 GB, CPUs 8-15), 8 loads at once, about 90 s for 388 programs. Raw verdict directories: `/workspaces/kprog-raw/verify-baseline-20261202/` (`verdicts/`, `verdicts-control/`, `inner/`).

## Map shapes

Every map is created from the request's metadata (type, key size, value size, max entries, flags, recorded globals, `BPF_F_RDONLY_PROG` frozen). Map-in-map outer maps (160 of 388 requests: Tracee 113, Tetragon 45, OTel 1, Katran 1) are created with the inner template the application created them with: `kprog/verify/inner_shapes.py` finds the program's BPF_PROG_LOAD in the run's post_rejit shim log (kprog-verdict line -> program hash -> load), takes the latest create of each outer map before that load and, as its template, the map created right before it. The stub inner map and the `VERIFY_INNER_SHAPES` switch are removed. Resolved shapes per request: `inner-shapes/<run>-<post>.json` (outer map -> type, key size, value size, max entries, flags). Examples: Tracee `events_map_version` inner = hash, key 4, value 64, 794 entries; Tetragon `string_maps_N` inner = hash, key 25/49/73/97/121/145/258/514/1026/2050/4098, value 1; `string_prefix_maps` inner = LPM trie key 260; Katran `lru_mapping` inner = LRU hash key 40 value 16 1000 entries, `vip_to_down_reals_map` inner = hash key 4 value 1 4096 entries; OTel `exe_id_to_N_stack_deltas` inner = array value 4, 256 to 8388608 entries. Inner `map_flags` are not in the shim log: BPF_F_NO_PREALLOC for LPM tries and Katran's `vip_to_down_reals_map` inner (balancer_maps.h), 0 otherwise. The verifier logs of all 388 requests contain no map-BTF, spin-lock, timer or kptr message.

## Fidelity control

The runs' own recorded B objects (388) loaded with these shapes: 388 of 388 verdicts equal the runs' own (92 accepted, 296 refused). `control-groups.md`, `control-verdicts.tsv`, `verdicts-control.tar`.

## Baseline: B generated at HEAD (`verdicts.tsv`, `groups.md`, `verdicts-head.tar`)

| App | Accepted / requests with recorded P | Run's own verdicts accepted (same requests) |
|---|---:|---:|
| OTel | 2 / 14 | 6 |
| Tracee | 17 / 167 (2 requests without recorded P) | 17 |
| Tetragon | 17 / 117 (1 request without recorded P) | 17 |
| BCC | 19 / 25 | 19 |
| Cilium | 33 / 64 | 33 |
| Katran | 0 / 1 | 0 |
| Total | 88 / 388 | 92 |

388 requests with P, 300 refused, 0 B generation failures.

## Refusal groups by the verifier's first error (300 refused)

Count x error line (apps), example program, B instruction. Counts of `kprog/results/verify-separate-20261201` (stub inner maps) for the same requests: scalar 144, outside memory range 89, unbounded min value 39, sleep helper 14, expected=ctx 4, subtract pointer from scalar 3, access beyond struct 2, one each for infinite loop, jumps too complex, stack write, modified ctx, bpf_context access. Accepted counts are the same per application (88 / 388).

| n | Error line | Apps | Example (run-post) | B instruction |
|---:|---|---|---|---|
| 162 | R? invalid mem access 'scalar' | tracee 72, tetragon 48, cilium 31, otel 6, bcc 4, katran 1 | otel `perf_unwind_perl` (post-4MUfKG) | `7166: r4 = *(u64 *)(r1 +0)` |
| 94 | math between map_value pointer and register with unbounded min value | tracee 53, tetragon 36, otel 5 | otel `perf_unwind_python` (post-OFJ1eS) | `3240: r2 -= r4` |
| 15 | R? tried to subtract pointer from scalar | tracee 15 | tracee `tracepoint__cgroup__cgroup_attach_task` (post-6ZvgvX) | `6950: r7 -= r6` |
| 14 | helper call might sleep in a non-sleepable prog | tetragon 14 | tetragon `generic_kprobe_process_event` (post-6yvtCV) | `43619: call bpf_copy_from_user#148` |
| 4 | R? type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, ... | tracee 4 | tracee `trace_security_socket_listen` (post-BGAWas) | `2012: call bpf_map_lookup_elem#1` |
| 3 | dereference of modified ctx ptr | tracee 2, bcc 1 | tracee `trace_do_sigaction` (post-hA2pHC) | `6585: r3 = *(u64 *)(r5 +0)` |
| 2 | access beyond struct (anon) at off N size N | tracee 2 | tracee `cgroup_skb_ingress` (post-Kz5ys3) | `38: r1 = *(u64 *)(r1 +0)` |
| 1 | infinite loop detected at insn N | otel 1 | otel `perf_go_labels` (post-VDKo39) | `1387: w2 &= 255` |
| 1 | R? min value is outside of the allowed memory range | tracee 1 | tracee `lkm_seeker_proc_tail` (post-Sx01ES) | `219: r5 = *(u8 *)(r5 +0)` |
| 1 | R? type=scalar expected=ctx | tracee 1 | tracee `lsm_file_open_test` (post-nsrlzF) | `5319: call bpf_get_stackid#27` |
| 1 | The sequence of N jumps is too complex | tetragon 1 | tetragon `execve_map_update` (post-FxkVRC) | `49: if r8 == r1 goto pc+79` |
| 1 | invalid write to stack R10 off=-N size=N | tetragon 1 | tetragon `event_execve` (post-JnVyYp) | `11: *(u64 *)(r10 -536) = r0` |
| 1 | invalid bpf_context access off=N size=N | bcc 1 | bcc `block_rq_insert` (post-MYuEid) | `115: r1 = *(u64 *)(r6 +8)` |

Run ids of the examples: Tracee x86_kvm_corpus_20261201_143829_608812, OTel x86_kvm_corpus_20261201_143228_292165, Tetragon x86_kvm_corpus_20261201_164031_677736, BCC x86_kvm_corpus_20261201_171741_396360, Cilium x86_kvm_corpus_20261201_172035_497709, Katran x86_kvm_corpus_20261201_131259_535375.

## Files
- `verdicts.tsv`: per program (run, app, post, entry, program type, run verdict, status, first error, B instruction), 391 rows (3 without recorded P).
- `groups.md`: per-app table and groups with examples (generated by `kprog/verify/groups.py`).
- `verdicts-head.tar`: per-request JSON and full verifier logs. `requests.tsv`: the 391 requests.
