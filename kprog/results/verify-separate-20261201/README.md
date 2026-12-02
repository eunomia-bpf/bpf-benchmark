# Verification as its own run, separate from timing, 2026-12-02 (run 2026-12-01T23:2xZ to 2026-12-02T00:5xZ)

Method: one request = one recorded P program with its metadata (kprog-verdicts post-* directory of an x86 corpus run).
No benchmark, runner, corpus, shim or timing-entry file is used or changed.

1. `kprog/verify/gen.py` runs the existing generator (`kprog/trusted_service.py generate-post`, HEAD sources; generator, specializer, loader library and packet-bounds compiler equal HEAD 8524c5a7a7 and the current HEAD) on the recorded P (`request.native.o`) and metadata of each request. Host, CPUs 8-11.
2. `kprog/verify/run_guest.sh` boots the kprog kernel (`kprog-ck/build-x86` bzImage, 7.0.0-rc2+) in an x86 KVM guest (vng, 4 vCPU, 16 GB, CPUs 8-11), loads the native-lab module of the base, and runs `kprog/verify/verify_guest.py`: per request it creates maps of the recorded shape (type, key, value, max entries, flags; a stub array as inner map of map-in-map, the metadata records no inner shape), writes the recorded globals at their value offsets, freezes `BPF_F_RDONLY_PROG` maps, and sets the expected attach type and attach BTF id the application used (tracing and LSM programs, from the BPF_PROG_LOAD line of the run's baseline log).
3. `kprog/verify/verify_b.cpp` (built against `libnative_loader.a`) calls the loader library's verify-only path `native_loader::trusted::load_trusted_worker` (B relocated against those maps, then `bpf_prog_load` by the stock verifier; no native image, no kernel service request). One verdict per request: accepted, or refused with the verifier log.
4. `kprog/verify/groups.py` tallies and groups by the verifier's error line.

Control (`x86-recorded-b-control/`): the same runner on the 388 B objects recorded by the runs themselves (`kprog/verify/recorded.py`). 388 of 388 verdicts equal the run's own verdict (92 accepted, 296 refused; every request the run accepted is accepted, every one it refused is refused).

## x86, B generated at HEAD (`verdicts.tsv`, `groups.md`)

391 requests in the five latest runs plus the Katran run; 388 have a recorded P, B generated for all 388 (0 generation failures, `generation.tsv`). Raw B objects: `/workspaces/kprog-raw/verify-separate-20261201/gen/` (464 MB, not committed).

| App | Run (image commit) | This run accepted / requests | Run's own verdicts accepted / emitted | Requests without recorded P |
|---|---|---:|---:|---:|
| OTel | x86_kvm_corpus_20261201_143228_292165 (c4c0275fa3) | 2 / 14 | 6 / 14 | 0 |
| Tracee | x86_kvm_corpus_20261201_143829_608812 (c4c0275fa3) | 17 / 167 | 17 / 169 | 2 (post-Mt2aDI, post-j2030Z; run verdict 0) |
| Tetragon | x86_kvm_corpus_20261201_164031_677736 (504772546c) | 17 / 117 | 17 / 117 | 1 (post-k7zlFg; no verdict in the run) |
| BCC | x86_kvm_corpus_20261201_171741_396360 (504772546c) | 19 / 25 | 19 / 25 | 0 |
| Cilium | x86_kvm_corpus_20261201_172035_497709 (504772546c) | 33 / 64 | 33 / 64 | 0 |
| Katran | x86_kvm_corpus_20261201_131259_535375 (f5b8771255) | 0 / 1 | 0 / 1 | 0 |
| Total | | 88 / 388 | 92 / 388 | 3 |

The accepted requests are the same requests as in the runs for Tracee, Tetragon, BCC, Cilium and Katran. OTel differs: `perf_unwind_hotspot`, `perf_unwind_v8`, `perf_unwind_dotnet` (R1 type=scalar expected=ctx at `bpf_tail_call`) and `perf_unwind_native` (R6 invalid mem access 'scalar', insn 4110) were accepted in the run (c4c0275fa3 image) and are refused with B generated at HEAD. Generator commits between c4c0275fa3 and HEAD: 5221f0ef01, e74c870632, 7f9748d4a8, 73d5d44fe3, f14c634b97, b74cb46908, 58195ec653 (the last five came after 504772546c).

## Refusal groups (300 refused), by the verifier's error line

Side: B = the B instruction is a generator-produced access or call; P = the native program's own access (read from the verifier line and the B instruction; the P program was not traced per request). The first verifier error ends the log, so one error per program.

| # | Error line | n | Apps | Side | Example (program, B instruction) |
|---|---|---:|---|---|---|
| 1 | R? invalid mem access 'scalar' | 144 | tracee 53, tetragon 48, cilium 31, otel 7, bcc 4, katran 1 | B | otel `perf_unwind_python` (post-OFJ1eS): `4127: *(u64 *)(r4 +0) = r1` |
| 2 | R? min value is outside of the allowed memory range | 89 | tracee 89 | B | tracee `trace_security_bpf` (post-039emL): `1038: r1 = *(u64 *)(r1 +0)` |
| 3 | math between map_value pointer and register with unbounded min value | 39 | tetragon 36, tracee 3 | B | tracee `uprobe__features_fallback_minimal_tailcall` (post-5SyFnl): `582: r3 -= r5` |
| 4 | helper call might sleep in a non-sleepable prog | 14 | tetragon 14 | not determined | tetragon `generic_kprobe_process_event` (post-6yvtCV): `43619: call bpf_copy_from_user#148` |
| 5 | R1 type=scalar expected=ctx | 4 | otel 4 | B | otel `perf_unwind_perl` (post-4MUfKG): `20909: call bpf_tail_call#12` |
| 6 | R? tried to subtract pointer from scalar | 3 | tracee 3 | B | tracee `trace_ret_vfs_read_tail` (post-LYc4yz): `8595: r5 -= r2` |
| 7 | access beyond struct (anon) at off N size N | 2 | tracee 2 | P (arm64 check 6 read the same program, group 11, as P) | tracee `cgroup_skb_ingress` (post-Kz5ys3): `38: r1 = *(u64 *)(r1 +0)` |
| 8 | infinite loop detected at insn N | 1 | otel 1 | B | otel `perf_go_labels` (post-VDKo39): `1387: w2 &= 255` |
| 9 | The sequence of N jumps is too complex | 1 | tetragon 1 | B | tetragon `execve_map_update` (post-FxkVRC): `49: if r8 == r1 goto pc+79` |
| 10 | invalid write to stack R10 off=-536 | 1 | tetragon 1 | B | tetragon `event_execve` (post-JnVyYp): `11: *(u64 *)(r10 -536) = r0` |
| 11 | dereference of modified ctx ptr | 1 | bcc 1 | B | bcc `inet_sock_set_state` (post-AgV8jz): `51: r2 = *(u16 *)(r2 +0)` |
| 12 | invalid bpf_context access off=N size=N | 1 | bcc 1 | P (arm64 check 6 read the same program, group 12, as P) | bcc `block_rq_insert` (post-MYuEid): `115: r1 = *(u64 *)(r6 +8)` |

Run ids of the examples are the post-* directories in the corpus runs above. Per-program rows (app, entry, program type, run verdict, status, error line, B instruction): `verdicts.tsv`; full verifier logs: `logs/head-verdicts.tar`.

## Comparison

- x86 runs (`kprog/results/x86-verify-20261201/head-image`, `replay-504772546c`, `master-f5b8771255`): accepted counts equal for Tracee 17, Tetragon 17, BCC 19, Cilium 33, Katran 0; OTel 2 here against 6 in the c4c0275fa3 run (4 requests above).
- Tetragon groups, same 117 requests, 17 accepted in both: B at HEAD gives invalid mem access 'scalar' 48, unbounded min value 36, sleep helper 14, jumps 1, stack 1 (100 refused). The replay run's B (recorded, `x86-recorded-b-control/groups.md`) gives scalar 67, unbounded min value 14, sleep helper 14, expected=ctx 3, jumps 1, stack 1.
- arm64 check 6 (`kprog/results/arm64-check6-20261201`): Tetragon 49/114, Tracee 53/169, Katran 1/1, Cilium 10/27, BCC 22/23, OTel 3/13 on the arm64 kernel.

## arm64

The arm64 B objects of check 6 are BPF bytecode and load in the x86 guest (`arm64-recorded-b-x86-kernel/`, 325 recorded B objects, 24 requests have no recorded B because B generation failed in the run: clang killed, Tracee 15, OTel 7, and 2 without verdict). The x86 kernel's verdicts differ from the arm64 check on 33 requests the arm64 kernel accepted: accepted here Tetragon 35/114 (arm64: 49), Tracee 40/154 (53), Katran 0/1 (1), Cilium 10/27 (10), BCC 17/23 (22), OTel 3/6 (3). The refusals that appear only on the x86 kernel are in groups such as `attach_btf_id N is not a typedef` (6, BCC), `attach_btf_id N points to wrong type name` (1, Tracee; arm64 BTF ids from the arm64 baseline log) and `invalid bpf_context access` (18: Tetragon 16, Tracee 1, OTel 1). The arm64 verdicts therefore need the arm64 kernel (qemu-system-aarch64 with the arm64 Image under TCG, or the Sparks); they stay the check 6 numbers above. No arm64 B was generated at HEAD and nothing ran on the Sparks.

## Files

`requests.tsv`, `requests-arm64.tsv` (run, app, post, entry, P path, metadata path, run verdict, attach type, attach BTF id); `generation.tsv` (per request: status, seconds); `verdicts.tsv`, `groups.md` (x86, B at HEAD); `x86-recorded-b-control/` (recorded B, same runner); `arm64-recorded-b-x86-kernel/`; `logs/` (verifier logs per set as tar, generation logs, `tool-attempts.tar`: runner outputs of five earlier tool versions that stopped on a missing service fd, missing debugfs, missing attach target, empty map contents). Scripts: `kprog/verify/` (requests.py, gen.py, recorded.py, verify_guest.py, verify_b.cpp, run_guest.sh, groups.py); verify-b binary sha256 9b7d112b6a7ae760a9cbe172a7f5e2080c260b0f689cbc2db64d1b138cc96702.
