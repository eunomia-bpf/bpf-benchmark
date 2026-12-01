# x86 per-program verification, HEAD 504772546c image, Tetragon, BCC and Cilium, 2026-12-01

Image `sha256:4ec5d5265ee8aaa08b87554f594f3663f64b0e69c1727671ea7d01bae1d3cc1b`. Image rebuilt from HEAD 504772546c (receipt image-receipt.json, equality in image-vs-head.json). Frozen make check, defaults (one 10 s sample per app, stats on), one guest of 4 vCPU and 16 GB on CPUs 8-11, order tetragon/observer, bcc/set, cilium/agent. Compiler intermediates of finished requests were deleted as the runs went. Entry log: entry-check.log.

Snapshot 2026-12-01T17:26:00.784278+00:00. Counts are emitted verdicts.

| App | Accepted / emitted | Requests without verdict | State | Failure classes by last verifier line |
|---|---:|---:|---|---|
| otel | 0 / 0 | 0 | not run | none observed |
| bcc | 19 / 25 | 0 | completed (suite status completed) | scalar provenance: 5; modified context pointer: 1 |
| cilium | 33 / 64 | 0 | completed (suite status completed) | scalar provenance: 31 |
| tetragon | 17 / 117 | 1 | completed (suite status completed) | scalar provenance: 67; helper call might sleep in a non-sleepable prog: 14; unbounded memory/arithmetic: 14; R1 type=scalar expected=ctx: 3; stack access: 1; verifier complexity: 1 |
| tracee | 0 / 0 | 0 | not run | none observed |
| katran | 0 / 0 | 0 | not run | none observed |

Files: `verdicts.json.gz` (per-program verdicts), `programs.tsv`, `summary.json`, `check-logs.tar.gz` with `log-manifest.json`.

## Image

Built from HEAD 504772546c with `build-image.py` under the image lock (`image-receipt.json`, status 0, previous image 61acff21ea20). The packaged `trusted_service.py`, `packet_bounds_ir.cpp`, `x86_sim_inline.h`, `x86_sim_local_bpf.h` and `trusted_specializer.py` equal HEAD (`image-vs-head.json`). The 119 staged native P files have the same bytes before and after the build and the same bytes as in image 61acff21ea20, whose 112 objects had executable sections equal to d295; the image payload equals the stage (424 files). Compiler intermediates of finished requests were deleted during the runs (`intermediates.txt`: 685 files, 8.6 GB).

## Comparison with master-f5b8771255 (`compare.py`, `comparison.json`)

| App | f5b8771255 accepted / emitted | HEAD accepted / emitted |
|---|---:|---:|
| tetragon | 16 / 114 | 17 / 117 |
| bcc | 19 / 25 | 19 / 25 |
| cilium | 42 / 57 | 33 / 64 |

Tetragon: the 47 "stack access" refusals are gone (1 remains, `event_execve`). Of them, 1 program (`generic_retkprobe`) turned into an accept; the others now stop at a later verifier line: scalar provenance rose from 49 to 67 (`generic_kprobe_*` from 42 to 56, `R2/R5/R7/R8 invalid mem access 'scalar'`), and 14 `generic_kprobe_*` programs reach "helper call might sleep in a non-sleepable prog" (14) and "math between map_value pointer and register with unbounded min value" (14). `generic_kprobe_*` per-program rows: `comparison.json`.

BCC: unchanged, 19 of 25 (5 scalar provenance, 1 modified context pointer).

Cilium: gained `cil_from_netdev`, `cil_host_policy`, `cil_to_host` and `tail_drop_notif` (one more accepted request each). Lost six programs that f5b8771255 accepted: `cil_lxc_policy` (2), `cil_to_netdev` (2), `tail_handle_snat` (3), `tail_ipv4_ct_egress` (2), `tail_ipv4_ct_ingress` (2), `tail_nodeport_rev_dnat` (2). All six now stop at the same pattern: `if wN == 0 goto pc+1` followed by `rM = *(u64 *)(rM + 0)` with "R? invalid mem access 'scalar'" (examples: `cil_lxc_policy` insn 16725, `tail_ipv4_ct_eg` insn 2048, `tail_nodeport_r` insn 509). A pointer read from a stack cell is a scalar in B after the three B frame changes; the f5b8771255 image (before them) accepted these. Extra requests on HEAD (64 against 57 emitted) are more agent loads in this run.
