# arm64 BCC instruction attribution

Run 17's retained counters locate the BCC mean difference mainly in `sys_exit`.
Its input code exposes ordered atomics, hash lookups and helper/stack work.
The retained material supports instruction-site counts and program-level time
decomposition; instruction-class times were not recorded. Existing material
alone supplies this receipt.

## Numbers and provenance

The frozen BCC reporting number remains **0.971**, five pooled qemu 05-29/30
runs in [summary.tsv](../../arm64-stats-20261201/summary.tsv).
Run 17 remains **0.962978885** (rounded 0.963), run
`arm64_qemu_corpus_19700101_000002_401464`, Spark spark-9773, root i.
Its staged HEAD is `2d580b5303`; root i's build source is
`5aac302f8b5727f564252445d048fffe06724447`.

| BCC run 17 retained quantity | Before analysis | After analysis |
|---|---:|---:|
| eBPF / native ns per call | 92.951026 / 96.524469 | 92.951026 / 96.524469 |
| Eligible program rows, eBPF / native | 12 / 12 | 12 / 12 |
| Eligible calls, eBPF / native | 6,016,476,557 / 5,779,668,434 | 6,016,476,557 / 5,779,668,434 |
| Native installations / replacements | 23 / 23 | 23 / 23 |

These are timing-run activity counts, distinct from verifier acceptance counts.
Production changes, added tests, new timings, image builds, guest boots and
verifier loads in this task are all zero.

The [retained BCC directory](../../arm64-slow-attribution-20261202/raw/arm64_qemu_corpus_19700101_000002_401464/details/)
contains `apps/bcc__set.json` and `shim-logs/bcc__set.post_rejit.log`.
Their SHA256 values are respectively
`69789472925a043202d9a608020fc6ebc6d08e304009f72dc226b7c84c11d615` and
`1825c4b8d401a79d138f24ebe43056f3bc0b6d8c39b59847c1053546d676ff4c`.

## Measured program attribution

The existing [counter decomposition](../../arm64-slow-attribution-20261202/bcc-counter-decomposition.tsv)
sums to native minus eBPF **3.573444 ns per application call**.
With native-phase weights, within-program `sys_exit` contributes
**3.284967 ns**, and `sys_enter` contributes **0.464041 ns**;
other programs and the call-weight term complete the sum.
`sys_exit` supplies 43.799793% of native calls and 37.53% of native time.
Its eBPF/native times are **75.207947 / 82.707908 ns per call**.
`sys_enter` is **101.625376 / 102.684835 ns**, 46.60% of native time.
Their native IDs are 165 and 152 in
[programs.tsv](../../arm64-slow-attribution-20261202/programs.tsv).

Holding run 17's eBPF mean and native call weights fixed, a 1.2 ratio requires
native mean **77.459188 ns**, a **19.065281 ns** reduction (19.751760%).
If all that reduction came from `sys_exit`, its mean would have to fall by
**43.528245 ns**, to **39.179663 ns**. This is target arithmetic on the
retained run, not a measured or predicted optimization benefit.

## Instruction classes and configured branches

The retained root's `bcc/syscount.native.o` SHA256 is
`36869c2e469b4c3a202331d20fcb40ef82e498c434e3f1217a2a2d93a7a237aa`,
equal to root i's [build receipt](../../bench-path-diff-20261201/root-i-build/result.json).
A static `llvm-objdump-18 -dr --mattr=+lse --no-show-raw-insn
--disassemble-symbols=sys_exit` of that object matches the retained
[run 17 disassembly](../../arm64-slow-attribution-20261202/disassembly/bcc-sys_exit-run17.txt)
byte for byte. The historical-source column uses the retained rebuild with
`-ffixed-x26`, documented in [its receipt](../../arm64-prev-version-20261201/README.md).
The table compares compilation inputs.

| Exclusive instruction class | Run 17 sys_exit | Historical-source sys_exit | Run 17 sys_enter |
|---|---:|---:|---:|
| Atomic instructions | 2 | 4 | 0 |
| BL / BLR call sites | 8 | 10 | 4 |
| Stack memory instructions | 11 | 9 | 4 |
| Other memory instructions | 61 | 28 | 7 |
| ADR / ADRP | 13 | 13 | 4 |
| Branches and RET, excluding calls | 42 | 24 | 5 |
| Remaining instructions | 46 | 43 | 10 |
| Total | 183 | 131 | 34 |
| Function bytes | 732 | 524 | 136 |

Each paired load/store counts once. The four historical atomic instructions
are two exclusive load/store pairs; retry/add/branch instructions are in the
other classes.

At staged HEAD, `runner/libs/app_runners/bcc_set.py:36` starts
`syscount -L -i 1`. The BPF source defaults `count_by_process` and
`measure_latency` to false; `-L` requests latency collection.
The process-name branch occupies 72 input instructions at object offsets
`[0x1e4,0x204)` and `[0x248,0x348)`: one call, 33 memory operations,
19 branches and 19 remaining instructions. The false `count_by_process`
path bypasses it. This expanded string copy explains much of the full-function
size increase without establishing a hot-path cost.

Frozen-scalar folding and O3 already exist in
`kprog/x86/perf_context_lto.cpp:351-385,466-478,578-585`, before final
helper/map linking. Installed `sys_exit` is 480 bytes against a paired
original 536 bytes (shim log lines 444-446). Input-class counts describe
pre-LTO code; installed bytes describe the composed program.

## Ordered atomic and call sites

The atomics are `ldaddal x8,x8,[x19]` at object offset **0x1d8**
(function offset 0x148), updating `val->count`, and
`ldaddal x20,x8,[x8]` at **0x354** (function offset 0x2c4), updating
`val->total_ns` (`vendor/bpf/bcc/libbpf-tools/syscount.bpf.c:106,110`).
The latter is conditional on `measure_latency`; both require a successful
data lookup and retain their acquire/release ordering.
The recipe already supplies `-march=armv8-a+lse`,
`-mno-outline-atomics` and O3; this input has no LL/SC retry loop.
The retained kernel selects relaxed STADD for non-fetch BPF ADD and LDADDAL
for fetch ADD (`vendor/linux-framework/arch/arm64/net/bpf_jit_comp.c:810-826`).
Installed run 17 atomic words are absent from these logs.
The [ordering record](../../arm64-perf-analysis-20261130/lse-store-rewrite.md)
documents removal of LDADDAL-to-relaxed-STADD rewriting. Discarding the
result leaves its ordering effects; relaxing them changes P's semantics.

CALL26 offsets below are function-relative; add 0x90 for object offsets.

| Offset | Target | Source path |
|---|---|---|
| 0x2c | bpf_current_task_under_cgroup | Cgroup filter |
| 0x34 | bpf_get_current_pid_tgid | PID/TID |
| 0xd8 | bpf_map_lookup_elem | Latency start hash |
| 0xe4 | bpf_ktime_get_ns | Latency timestamp |
| 0x138 | bpf_map_lookup_elem | Data hash |
| 0x154 | bpf_get_current_task | Process-name branch |
| 0x18c | bpf_map_update_elem | Data miss/initialization |
| 0x1a8 | bpf_map_lookup_elem | Lookup after initialization |

The latency-enabled, filter-disabled, process-name-disabled hit path has
four input helper calls: PID/TID, start lookup, clock and data lookup.
Misses add initialization work; eight static sites are not eight calls per
event. PID 773's map creates record start key/value/max_entries **4/8/8192**
and data **4/32/8192**, both hashes (log lines 203-206).
Array inlining cannot replace them.
The linker already selects known hash targets and specializes current-task
calls (`native_link/src/main.rs:2423-2506`). Remaining calls use one to four
MOVZ/MOVN/MOVK instructions plus BLR (`main.rs:1400-1449`).
This identifies a code-generation location, rather than the surviving run 17
call count or its nanosecond share.

The 11 stack sites comprise three prologue operations, two key/TID stores
and two alternative three-operation epilogues. A normal input path uses one
epilogue, hence eight stack operations. The 48-byte frame saves x19-x22 and LR.
Entry save-pair stripping already exists (`main.rs:1912-1948,2253-2259`);
final wrapper preservation belongs to the kernel/module. Eleven input sites
cannot be counted as eleven dynamic spills in the installed body.

## Optimization locations and retained material

The design permits generation flags and semantics-preserving LTO
(`kprog/docs/design.md:133-143`). Compiler follow-up locations are live
helper/map binding and register allocation around the remaining hash/clock
calls, with scalar folding checked against actual frozen flags.
LSE, O3, scalar folding, array specialization and hash-target binding already
exist. Atomic ordering, hash operations and helper clobber/ABI effects remain
part of P's semantics.

Direct BL could reduce address materialization when the final target distance
is known. The upload transport has `relocs_path_fmt = nullptr`
(`native_loader.cpp:256`), and its parser accepts x86 rel32 only
(`native_loader.cpp:610`). This route requires a frozen transport change.
Kernel wrapper frame changes also cross the frozen kernel/module boundary.

The inspected run retained counters, load verdicts, installed lengths,
source tags and input objects. It did not retain installed native/JIT bytes,
complete per-program link plans, frozen-scalar snapshots, path frequencies
or instruction-class cycle counters. The existing material identifies the
measured program and instruction/setting candidates above; an exact ns split
among ordered atomics, hash/helper calls and stack work remains unrecorded.
Performance is frozen. No follow-up timing or production edit is started;
every recorded number is preserved.
