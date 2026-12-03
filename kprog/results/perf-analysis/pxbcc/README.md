# Frozen x86 BCC per-call analysis

The reported BCC result is **1.075x**, from
`x86_kvm_corpus_20261129_133456_574900`, image `d29537538491`, source
`28feb136382d5b97af858b1d2269099839d4034f`. The retained counters locate
70.968% of native BPF time in syscount's `sys_enter` and `sys_exit`.
The same image's retained code exposes a concrete extra dispatch on the
hottest entry: native `sys_enter` calls `bpf_map_update_elem`, while the
eBPF JIT calls `htab_map_update_elem` directly. The loader's filtered
symbol table omits the map-type update/delete functions that its link
schema tries to bind. This is an existing LTO binding opportunity; this
receipt changes records only.

## Run and accounting

The run used stats on, three 180-second samples per arm, all eight BCC
tools, load-time native replacement, and no benchmark rewriting passes.
`runner/libs/app_runners/bcc_set.py:36` at the source revision starts
syscount with `-L -i 1`. This enables its latency measurements: the native
path still timestamps and updates a HASH map on every syscall entry,
then looks up the start and data HASH maps and atomically updates count
and accumulated latency on syscall exit.

The reported metric is the frozen parser's sum of time divided by sum
of calls over records with `run_cnt_delta >= 100`, followed by division
of eBPF ns/call by native ns/call. It is not an unweighted program mean.
All 25 records per arm are retained in [programs.tsv](programs.tsv).

| Arm | Program records | Parser-selected | Calls in selected records | Time in selected records (ns) | ns/call |
|---|---:|---:|---:|---:|---:|
| eBPF | 25 | 17 | 6,636,242,376 | 769,050,160,479 | 115.886388 |
| Native | 25 | 15 | 7,117,618,132 | 767,314,392,095 | 107.804939 |

The quotient is 1.074963622, reported as 1.075. The selected-record
counts follow the existing parser: native vfsstat fsync and create each
record 42 calls, while their eBPF records have 106 and 221. Both arms
have 25 program records and the native log has 25 replacement receipts.
These are runtime records, not verifier acceptance counts.

## Where the recorded per-call time goes

IDs distinguish the repeated truncated program names. The object names
identify the BCC tool; attach names come from the timed run's shim logs.
Time shares use each arm's selected total; the native share is shown here.

| Object and program | eBPF ID / native ID | eBPF calls | Native calls | eBPF ns/call | Native ns/call | Native time share |
|---|---|---:|---:|---:|---:|---:|
| syscount.native.o: sys_enter | 51 / 159 | 2,957,768,236 | 3,145,933,233 | 84.670 | 84.653 | 34.707% |
| syscount.native.o: sys_exit | 68 / 172 | 2,957,768,244 | 3,145,933,236 | 100.839 | 88.444 | 36.261% |
| opensnoop.native.o: sys_exit_openat | 24 / 174 | 93,550,892 | 106,789,754 | 1443.809 | 1273.470 | 17.723% |
| capable.native.o: cap_capable return | 20 / 162 | 123,378,548 | 127,710,888 | 357.328 | 336.440 | 5.600% |
| runqlat.native.o: sched_switch | 77 / 178 | 126,310,388 | 163,846,284 | 118.607 | 96.634 | 2.063% |

Syscount's two hooks account for 89.140% / 88.398% of selected calls in
the eBPF/native arms and 71.347% / 70.968% of their time. The first four
rows account for 94.292% of native time. This locates the dominant work
in syscall latency bookkeeping and open/capability event collection.
The measured `sys_enter` average is essentially equal across the two
arms even though its native instruction sequence is shorter.

## Static code and map bindings

The timed run kept aggregate counters and load/attach logs. Static code
comes from the earlier check `x86_kvm_corpus_20261129_100756_897932` on
the exact same image, under
`kprog/results/core-header-route-20261128/x86-check-map-identity-20261129/observations/`.
The check controller records the full image digest; the image controller
records its source revision. Syscount's original BPF tags and original
and native JIT lengths match the timed run's log. These are two distinct
runs: no timing result from the check is used in this receipt.

The installed syscount `sys_enter` has 108 eBPF-JIT bytes and 74 native
bytes, decoding to 26 and 18 instruction rows including the entry NOPs.
Their calls, with offsets relative to each captured entry, are:

| Call | eBPF JIT | Native |
|---|---|---|
| PID/TID | +0x14: bpf_get_current_pid_tgid | +0x10: bpf_get_current_pid_tgid |
| Timestamp | +0x3b: bpf_ktime_get_ns | +0x19: ktime_get_mono_fast_ns |
| HASH update | +0x5e: htab_map_update_elem | +0x39: bpf_map_update_elem |

Both clock paths reach `ktime_get_mono_fast_ns`: the frozen kernel's
`bpf_ktime_get_ns` wrapper calls that function. Native entry already
eliminates that wrapper. Its HASH update retains the general wrapper,
whose frozen kernel source contains an RCU assertion and dispatches through
`map->ops->map_update_elem`. The eBPF JIT calls the HASH operation directly.

The captured syscount maps have identical shapes in both arms:
`start` = HASH, key 4, value 8, 8192 entries; `data` = HASH, key 4,
value 32, 8192 entries. Both captured `syscount.rodata` values are
`00000100` followed by 44 zero bytes: `measure_latency=1`, with
`filter_cg`, `count_by_process`, `filter_failed`, `filter_errno` and
`filter_pid` zero. The native link plans carry these same constants.
The `sys_enter` map patch is `start` at blob offset 25, and the retained
JIT binds its literal to the same `start` address used by `sys_exit`.

The `sys_exit` code has 406 / 272 bytes. Native uses the existing
`kprog_htab_elem_k4` lookup and direct clock binding; its common hit path
performs two HASH lookups, then `lock incq` and `lock add`. Its data-map
initialization branch retains the generic update call. Shorter text does
not remove these map, clock and atomic operations.

The retained opensnoop exit code calls `bpf_probe_read_user_str`,
`bpf_get_current_comm`, `bpf_get_stack_tp` and `bpf_perf_event_output_tp`
in both arms, plus HASH lookup and delete. The native delete goes through
`bpf_map_delete_elem`, where the eBPF JIT calls `htab_map_delete_elem`.
The capable return hook likewise retains current-comm and perf-output
helpers and a generic delete. These observations identify the operations
in the next two largest time contributors; helper-level nanoseconds were
not retained for this timing run.

## Exact loader defect and the existing optimization

At source `28feb1363`:

- `kprog/libnativeloader/src/native_loader.cpp:1213-1267` constructs a
  filtered `kallsyms_table` from supported helpers, typed helpers, runtime
  calls and selected lookup functions. The runtime list contains the
  clock but omits `htab_map_update_elem` and `htab_map_delete_elem`.
- `native_loader_link_schema.hpp:205-220` asks that filtered table for
  the HASH update and delete symbols, and emits
  `bpf_map_update_elem@<map>` / `bpf_map_delete_elem@<map>` only when
  both addresses are present.
- `kprog/x86/native_lab/native_link/src/main.rs:375-390` selects the
  map-specific binding when present, otherwise the generic helper.

The captured kernel symbol table contains both HASH operation symbols,
but the retained syscount plans have no map-suffixed helper bindings.
Their update sites explicitly specify `kind=call` and the generic
`bpf_map_update_elem` address. The captured JIT confirms the resulting
call target. This traces the missing binding from symbol selection
through the plan to emitted instructions.

The concrete optimization is to retain those existing map-operation
symbols in the loader's filtered symbol table, allowing the existing
map-specific LTO binding to select the same operation as the eBPF JIT.
This preserves the HASH update/delete operations and all clock/map/event
work. It follows the design's link-time binding of maps and helpers.

This exact symbol-list change already exists as historical commit
`350a52e23281f518cf2aac0967d9fa393c22f996` (2026-11-29 19:15Z,
11 added production lines). It was explicitly reverted by
`db1a1ddf17e419d692bc475e2bf205080c885470` (2026-11-30 00:07Z)
on the operator's freeze instruction. Both are historical references;
this task applies neither change. The frozen result stays 1.075.

## What the retained material establishes

The counters identify the programs carrying the time. The same-image
code identifies the repeated map/clock/atomic work and a precise extra
native update/delete dispatch caused by the loader symbol whitelist.
The timed run did not retain its installed JIT blobs, link plans, map
snapshots or instruction-level profiles. Its counters therefore do not
assign nanoseconds to the generic wrapper, HASH update, clock or atomic
instructions separately. The earlier capture supplies static evidence
for the image's code generation and binding, with its own run identity.

The arithmetic native target for 1.2x at the recorded eBPF aggregate is
96.571990 ns/call, 11.232949 ns below the recorded native aggregate.
This is target arithmetic, not an estimated benefit from the binding
change. The retained material does not measure whether that change
alone reaches 1.2x. The available next step under the freeze is to retain
this located optimization for a future authorized code change; no
performance or verifier rerun is required for this records-only task.

## Evidence and checks

[Evidence](evidence.json) records original-input SHA-256 hashes, exact
source revision hashes, selected sums, call/time shares, static
syscount disassembly, secondary helper-call lists, link-plan constants
and map metadata. Symbol names were resolved from the captured guest's
`kallsyms.txt`, using each function's captured load address. The frozen
kernel source is submodule commit
`83e0fabe355d6cf682ba9ce2bb575f1ee1214a16`, not the current kernel tree.
The offline reader and its output remain at
`/workspaces/kprog-raw/pxbcc/analyze.py` and `analysis.log`.

The reader checked the original syscount tags, both arms' JIT lengths,
image/source provenance, absent map-specific update/delete bindings,
and all 50 program records, and reproduced the frozen aggregate from
retained counters. No application, generator, kernel, image, workload,
configuration or reported number was changed. BCC program records before
and after this task remain 25 per arm; no verifier acceptance count was
produced or changed. Production-code delta: 0 lines.
