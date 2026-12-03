# Tetragon arm64 run 17: retained-code cost analysis

Run 17 remains **1.419242** (446.162477 ns eBPF / 314.366771 ns native), run `arm64_qemu_corpus_19700101_000002_659850`. The May reference remains **1.767**, run `arm64_qemu_corpus_recorded_20260530_vmclock_000005_562503`, as recorded in `../../arm64-stats-20261201/stats.tsv`. The frozen reported Tetragon number remains 1.767 in `../../arm64-reported-20261202/README.md`.

The retained counters locate the native time in the tracepoint entry and in kprobe entries whose durations include their program-array tail chains. The retained inputs locate concrete map/helper binding, stack initialization and filter-field accesses. The available files do not assign the difference from 1.767 to an executed instruction or setting: run 17's final optimized proofs, link plans and installed instruction bytes are absent from the inspected local material. This receipt records that evidence boundary and the specific LTO opportunity below.

Production lines changed: 0. Tests added: 0. Timing runs, image builds, guest starts, B generation and verifier loads: 0. Tetragon thresholded active eBPF/native counts **21/23 -> 21/23**; native installations **288 -> 288**. The 287 counter records in each phase and the 288 installation log entries are separate recorded counts. The other applications' records are unchanged.

## Inputs and provenance

- Run 17 JSON and post-load log: `../../arm64-slow-attribution-20261202/raw/arm64_qemu_corpus_19700101_000002_659850/details/`. The existing `apps.tsv`, `programs.tsv` and `objects.tsv` in that receipt supply the original numbers, IDs and root-i provenance.
- Root i: `../../bench-path-diff-20261201/root-i-build/result.json`; source commit `5aac302f8b5727f564252445d048fffe06724447`, staging HEAD `2d580b5303`, image `248a36b5d66f4c1a17ff4894c16bd7dfb3c1e44166a9283a1e515dd9d605404d` (`../../arm64-spark-run17-20261201/README.md`). The inspected current objects under `.cache/qemu-arm64-root/artifacts/user/native-bpf/arm64/tetragon/` match that build receipt's hashes.
- Comparison inputs: `/workspaces/kprog-raw/arm64-prev-version-x26-20261201/stage/tetragon/`. These are the retained bd6fae74be-source rebuild with x26 reserved, described in `../../arm64-prev-version-20261201/README.md`. They describe a rebuilt source comparison, not retained machine code from the May timing run.
- `pipeline-sources.tsv` hashes eight implementation files at the root-i source commit; all eight match the inspected working files. `sources.tsv` hashes the inspected data and object files. `functions.tsv`, `calls.tsv` and `closures.tsv` cover all 48 generic functions in the three selected objects and their rebuilt-source counterparts, with 1,173 named external call sites. `frontend-closures.tsv` covers the 24 current frontend-IR entry closures.
- Read-only audit scripts and logs are retained on the PVC at `/workspaces/kprog-raw/patetragon/`; compiler-IR/disassembly products were written under `/var/tmp/kprog-tmp/patetragon/`. No object was rebuilt or loaded.

## Counter localization and entry correspondence

`counter-groups.tsv` reproduces the run-17 groups with the existing >=100-call rule. `hot-programs.tsv` retains all 23 eligible native IDs, installed lengths, original tags, load hashes and log-line joins.

| Native group | Eligible instances | ns per call | Share of native program time |
|---|---:|---:|---:|
| generic_tracepo | 1 | 287.853842 | 50.319807% |
| generic_kprobe_ | 17 | 425.563839 | 48.278292% |
| generic_retkpro | 5 | 46.974239 | 1.401901% |

The hottest individual IDs are 711 (tracepoint, 50.319807%) and 577 (kprobe, 19.097208%, 2100.712357 ns/call). The source-object comparison adds more information than the kernel's truncated names:

- ID 711: log lines 8242-8245 carry a 3348-instruction load, original tag `4462453a4dda1451`, original/native sizes 15960/13520 bytes. Among the named v61 source objects, that instruction count corresponds uniquely to `bpf_generic_tracepoint_v61.o:generic_tracepoint_event`.
- ID 577: lines 5817-5820 carry a 421-instruction load, original tag `65d2d3da33ab5312`, sizes 2152/1304 bytes. Its corresponding source shape is `bpf_generic_kprobe_v61.o:generic_kprobe_event`. ID 885 has the same original tag and load count but its own counters and installed address.
- These are instruction-count correspondences within the named source objects, not a reproduced bytecode-tag match. The manifest chooses generic versus multi-kprobe by the presence of helper 174; both candidate native objects are covered. Repeated names are preserved as groups and IDs, not paired across phases by order.

Both entry inputs have one named tail-call site. `bpf_generic_tracepoint.c:285` transfers through `tp_calls` to FILTER; `generic_calls.h:77` does the same through the kprobe call array. The kprobe array in `bpf_generic_kprobe.c:33-54` maps FILTER to `generic_kprobe_process_filter`, SETUP to `generic_kprobe_setup_event`, PROCESS to `generic_kprobe_process_event`, and subsequent argument/action/output stages. FILTER can continue filtering or move to SETUP (`bpf_generic_kprobe.c:119-134`).

The entry counter includes tail-target execution: the outer program accounting wrapper surrounds the invocation, while the arm64 tail template transfers to the target without a new wrapper (`native_link/src/main.rs:1470-1513`; existing accounting evidence in `../../arm64-perf-analysis-20261130/README.md:531`). A small installed entry or a zero-count target therefore does not partition the 2100.712357 ns of ID 577. The tables' direct-call closures deliberately exclude program-array successors and helper callbacks such as the filter's `bpf_loop` callback.

## Stack accesses and helper sites

These counts describe the selected native input before load-time specialization. Stack counts are instruction sites addressing SP; pair instructions count once. They do not count memory traffic through pointers derived from SP, dynamic execution frequency or executed spills.

| Input function | Bytes | SP memory sites | Zero-store sites | Other SP sites | Entry frame bytes |
|---|---:|---:|---:|---:|---:|
| run17 tracepoint event | 11116 | 474 | 73 | 401 | 112 |
| rebuilt-source tracepoint event | 12304 | 385 | 7 | 378 | 128 |
| run17 tracepoint filter | 9028 | 175 | 25 | 150 | 288 |
| rebuilt-source tracepoint filter | 8140 | 176 | 11 | 165 | 288 |
| run17 generic kprobe event | 852 | 19 | 3 | 16 | 96 |
| rebuilt-source generic kprobe event | 1068 | 30 | 7 | 23 | 128 |

Of the tracepoint entry's additional 89 static SP-memory instructions, **66 are additional stores of zero** and 23 are other memory instructions. The count does not establish 89 extra spills. The filter input has 175 versus 176 SP-memory sites. Current generic and multi-kprobe filter inputs have the same 9028-byte, 175-site shape; the multi-kprobe entry adds an attach-cookie helper site.

The current tracepoint entry's 181 external named call sites comprise 54 map lookups, 40 map updates, 75 `bpf_probe_read_user`, eight current-task calls and one each for current cgroup, pid/tgid, boot clock and tail call. The filter has 58 lookups, four updates, 23 user reads, ten `memset` sites, one `bpf_loop`, three current-task sites, two pid/tgid sites, one clock and one tail call. These are alternative control-flow sites, not per-invocation helper counts. `native-helpers.h:219-263` contains the kernel-address read path and user-read fallback; a user-read relocation alone does not show that the fallback executed.

The tracepoint event has no direct LSE atomic site. The filters have four ordered LDSETAL sites; their frontend direct-call closure contains the seq_cst OR in `__update_mb_task`. Ordering is part of the existing behavior. The 48-function census includes other tail stages without assigning their sites a dynamic frequency.

## CO-RE field offset through the filter path

`thread-pid-sites.tsv` checks the 42 object/function sites named in `../../arm64-perf-analysis-20261130/tetragon-thread-pid-offsets.tsv` against root-i P. All 42 use ADD immediate **2360 (0x938)**, matching the recorded kernel BTF member `task_struct.thread_pid` (`kernel-BTF-offsets.tsv` in that receipt). Forty-one remain at the recorded relative offset. `bpf_execve_event_v61.native.o:event_execve` moved from +0x340 to +0x324; the same ADD word is unique in that function and is recorded at its current location.

For example, the tracepoint filter's ADD is at text 0x7d40, followed by the existing address-sign branch and pointer load. The earlier +96 and current +2360 both fit the ADD immediate encoding and each occupy one instruction. The offset correction changes the addressed member, not the instruction count at that site. It belongs in the filter's tail-chain path rather than in the tracepoint event's direct machine-call closure. Dynamic field values, branch outcomes and tail-stage frequencies were not kept by the inspected run records, so this receipt gives the concrete address and instruction without assigning a nanosecond contribution.

## LTO closure and a concrete optimization direction

The root-i pipeline has two distinct frontend-IR paths. `native_loader_trusted.cpp:3218-3270` guards the initial context/function re-emission with `__x86_64__`. Separately, `native_link/src/main.rs:437` calls `frozen_ir::specialize` for either architecture. At `frozen_ir.rs:33-42`, kernel-mode linking re-emits embedded `.llvmbc` when frozen scalar values, LPM shapes or a perf-event program require it. Tetragon's objects retain frontend IR and the two one-byte read-only symbols `CONFIG_ITER_NUM` and `PARENTS_MAP_ENABLED` (`rodata-symbols.tsv`); the inspected log also records LPM map creation. The log does not retain the selected entry's actual immutable-value/LPM link plan, so it does not establish which branches were removed by this path.

Frontend closures contain 19 functions for the tracepoint event and 43 for its filter; optimized input machine code has already inlined each of those ordinary direct-call closures into one function. Those are different compilation stages. Shared frozen-data/LPM LTO can change the closure again. After specialization, the linker discovers the machine closure, binds calls/maps and expands its arm64 templates (`main.rs:500-527,2373-2506`). Current-task calls already become MRS SP_EL0; array/per-CPU-array lookups already inline; known hash lookups select their concrete map operation. Remaining external calls use immediate-address materialization plus BLR, not one BL instruction (`main.rs:1400-1449`). Exact materialization length depends on the actual target address.

A specific ordinary-LTO opportunity is **carrying live array shapes into frontend IR before final code generation**, then optimizing the expanded lookup together with its caller. The tracepoint event begins with key zero and lookups of `process_call_heap` and `config_map` (input text 0xa808-0xa834; `bpf_generic_tracepoint.c:184-196`). Their manifest shapes are per-CPU array/array, key size 4, max entries 1, value sizes 25632/736. The present machine array template reloads the key and emits its bounds/NULL branches (`main.rs:1515-1568`), after ordinary compiler optimization. The shared frozen-IR path currently forwards only LPM map types (`frozen_ir.rs:33-36`), although `perf_context_lto.cpp:176` has typed lookup lowering. Supplying exact live array facts at that existing LTO boundary would let ordinary optimization fold constant-key work and shorten its live ranges while preserving lookup behavior. The final proof/link plan must first show which of these sites survives in run 17. This is a code-local candidate, not a measured speedup.

This direction follows `kprog/docs/design.md:135-143`: link-time binding/inlining of map operations and helpers, followed by whole-program optimization that preserves semantics. It changes neither application configuration nor field meaning. Runtime helper-return behavior, memory ordering, mutable map contents and the native tail ABI remain part of the behavior an optimization must preserve. No production edit is made under the performance freeze.

## Remaining material and checks

The next step is to recover any retained run-17 guest cache `/tmp/native_kernel_link_cache/`: entry link-plan JSON, `.frozen.proof.o` when emitted, `.proof.o`, `.blob.bin`, `.map-patches.tsv` and `.abi.tsv`, bound to the log's load hashes/IDs. Installed native/JIT instruction dumps and the loaded program-array contents would resolve the remaining instruction and tail-chain attribution. The inspected local copied run directory has the JSON and shim log; the host root is the staged root, not a retained post-run guest cache. Those absent files cannot be reconstructed exactly from installed byte lengths or rebuilt comparison objects. The task started no guest, build, timing run or remote cache collection.

The read-only checks reproduce the six run-17 group means/contributions, retain all eligible native IDs, verify selected P against root-i hashes, check all 42 field instructions and pin eight pipeline sources. Scripts: `python3 /workspaces/kprog-raw/patetragon/analyze.py`, then `python3 /workspaces/kprog-raw/patetragon/finalize_evidence.py` (CPU 18, stdin `/dev/null`; no compilation or execution of P). Their logs remain under the same PVC directory. All reported performance and verifier records remain unchanged.
