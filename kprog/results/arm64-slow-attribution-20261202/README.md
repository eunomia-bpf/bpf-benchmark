# arm64 run 17 slow-application attribution, 2026-12-02

Run 17's five application records, 760 program counter rows and 114 native-object/manifest hashes are read here. The per-call numbers reproduce the existing run 17 table. Production code is unchanged. The current freeze hook refuses additions to the compiler flags, native linker and loader, including the optimization locations named by this task; the check and source lines are recorded below.

## Sources and reproduction

- `raw/`: the five app JSONs and five post-load shim logs copied from the two Sparks' retained run 17 directories. The run id is the directory name. `source-spark1.sha256` and `source-spark2.sha256` are hashes read on the source hosts. `source-check.log`: all ten copied files match those source hashes. `sources.tsv` records paths, sizes and hashes.
- `objects.tsv`: all 109 P objects and five manifests of these applications match `../bench-path-diff-20261201/root-i-build/result.json` byte for byte. The retained root's native-link also matches the build receipt. `source-state.json` pins the read HEAD, source-file hashes, root i build source and native-link hash. Run 17's staging record names HEAD `2d580b5303` and image `248a36b5d66f` (`../arm64-spark-run17-20261201/README.md:3`).
- `audit.py`: `taskset -c 16,17 python3 kprog/results/arm64-slow-attribution-20261202/audit.py`. It reads retained files and disassembles P. `audit.log`, `apps.tsv`, `programs.tsv`, `groups.tsv`, `workloads.tsv`, `hot-code.tsv` and `hot-relocations.tsv` are its outputs. The comparison objects are the existing bd6fae74be-source build plus `-ffixed-x26`, at `/workspaces/kprog-raw/arm64-prev-version-x26-20261201/stage`; build provenance is `../arm64-prev-version-20261201/README.md:32`. Their code was also used in run 18; its eight oops remain recorded in `../arm64-spark-run18-20261202/`.
- `disassembly/`: 12 functions in the retained run 17 P and the retained May/June-source P, 24 disassemblies. These are pre-load functions. The loader's context/frozen-data LTO runs before its proof/kernel linking steps (`native_loader_context_lto.hpp:3` and `native_loader.cpp:3100`). Static P counts below therefore describe compilation inputs; installed sizes come separately from counters and the shim log.

The per-call formula is `sum(run_time_ns_delta) / sum(run_cnt_delta)` over each phase's programs with at least 100 calls, followed by eBPF/native. It is the formula of `../arm64-spark-run17-20261201/numbers.md:3`. All program rows, including rows below that threshold, stay in `programs.tsv`. The May/June references below are the existing pooled references in `../arm64-stats-20261201/summary.tsv`, as used by the task.

## Recorded numbers and counts

| app | eBPF ns | native ns | eBPF/native | May/June reference | active eBPF/native | native installations |
|---|---:|---:|---:|---:|---:|---:|
| BCC | 92.951026 | 96.524469 | 0.962979 | 0.971 | 12/12 | 23 |
| Katran | 162.310891 | 165.387549 | 0.981397 | 1.098 | 1/1 | 1 |
| OTel | 261.345004 | 246.854521 | 1.058700 | 1.183 | 1/1 | 13 |
| Cilium | 1003.449238 | 965.690982 | 1.039100 | 4.581 | 2/2 | 64 |
| Tetragon | 446.162477 | 314.366771 | 1.419242 | 1.767 | 21/23 | 288 |

These counts and numbers are unchanged before and after this work. Installation counts come from `jit-info native` records, with an equal number of `replaced prog=` records in each application log. Every app JSON reports `status=ok` and an empty app error; the five post logs contain no native-loader failure/error line. The sample/component commands, configurations, return codes and durations are retained in `workloads.tsv` and the original JSONs. No measurement/parser/configuration fault is established for run 17 by these checks.

## BCC

`sys_enter` accounts for 46.60% of native program time and `sys_exit` for 37.53% (`programs.tsv`, post IDs 152 and 165). Their per-call times are 101.625376/102.684835 ns and 75.207947/82.707908 ns (eBPF/native). The remaining named groups and their complete counts are in `groups.tsv`.

An exact counter decomposition of the 3.573444 ns application mean difference is in `bcc-counter-decomposition.tsv`: with native-phase call weights, the within-`sys_exit` mean difference contributes 3.284967 ns and within-`sys_enter` contributes 0.464041 ns. Other groups and changing call weights supply the remainder. This is arithmetic on the retained counters; it does not assign that cost to one instruction.

The run 17 `sys_exit` input has two LDADDAL sites at object offsets 0x1d8 and 0x354, eight named helper call relocations, 732 bytes and 11 stack accesses. The retained May-source function has four exclusive load/store instructions, 524 bytes and nine stack accesses (`hot-code.tsv`; `disassembly/bcc-sys_exit-*.txt`). Run 17 already uses `+lse`; adding that flag again supplies no change. The count/latency updates are `vendor/bpf/bcc/libbpf-tools/syscount.bpf.c:106,110`. The current installed `sys_exit` is 480 bytes; its paired original in the post-load log is 536 bytes, at lines identified by native ID 165 in `programs.tsv`.

The smaller `fentry_vfs_open` input is 28 bytes, contains a relaxed LDADD, and has no helper call. Its run 17 times are 26.699417/29.638041 ns. The native log's 152-byte installation versus the 88-byte original includes the existing wrapper (`native_loader.cpp` jit-info records, linked through `programs.tsv`). That wrapper is kernel/module code outside this task's optimization locations.

The current LDADDAL ordering is retained. The prior LD-to-relaxed-store rewrite was removed for changing memory ordering (`../arm64-perf-analysis-20261130/lse-store-rewrite.md:21`). It is not a semantics-preserving LTO candidate.

## Katran

One active program, `balancer_ingres`, supplies the application counter. The native installation is 9952 bytes; the baseline snapshot is 14456 bytes and the paired original from the post-load log is 14440 bytes (`programs.tsv`, native ID 16; original log line 58). The retained input `balancer_ingress` is 7108 bytes with 84 external named CALL26 relocations and three local calls; the May-source input is 7396 bytes with 82 register-indirect calls and three local relocations. Both inputs have zero atomics. Native input stack accesses are 215 versus 211 in the May-source input. Atomics cannot supply this application's 3.076658 ns mean difference.

The input's helper/map call sites are enumerated in `hot-relocations.tsv`. The current linker binds named external calls at `main.rs:2373` and materializes each remaining helper address before BLR at `main.rs:1445`. Known arrays/per-CPU arrays inline; known LRU/hash maps take their map-specific target (`main.rs:2437`). Actual run 17 call-target/lookup counts cannot be extracted from the retained app JSON and shim log: neither records the final blob or complete link plan. No unresolved-helper or wrong-map fault is established for this run.

## OTel

Only `native_tracer_e` reaches the counter threshold in either phase. It supplies the application mean; the native installation is 2968 bytes versus a 4112-byte original (`programs.tsv`, native ID 45, paired original log line 260). Its retained input `native_tracer_entry` is 4340 bytes with 64 named external call relocations and 152 stack accesses; the May-source input is 4780 bytes with 65 indirect calls, two named external call relocations and 163 stack accesses.

A concrete input difference from bd6fae74be is `vendor/bpf/otel/support/ebpf/tracemgmt.h:758`: TRACE_SAMPLING first obtains the physical register pointer from the perf-event context before `get_usermode_regs`. The historical source passes the context directly. The implementation and earlier context diagnosis are recorded in `../changes-since-0529/README.md:39`. This source difference and the helper representation differ across versions. The retained run 17 records do not measure their individual contributions to the May/June ratio change. The current loader performs context and frozen-data LTO through `native_loader_context_lto.hpp:45`; the surviving raw P call count is not a count of calls executed in run 17. The current native input contains no atomic operation in this entry.

## Cilium

Two `cil_from_contai` instances supply the complete counter: native IDs 277/339 take 948.926872/982.458929 ns per call. Their installed P are each 952 bytes, versus 1392-byte originals (`programs.tsv`, original log lines 997 and 1208). The table preserves both instances and their original post-load tags; it does not pair baseline instances with post-load instances by the truncated name alone.

The retained input `cil_from_container` is 1712 bytes with 25 named external calls and 48 stack accesses; the May-source input is 1196 bytes with 19 indirect calls and 28 stack accesses. The entry itself has no atomic. Its tail-program inputs contain six ordered LSE sites in `tail_ipv4_ct_egress` and four in `tail_ipv4_policy`; the corresponding May-source functions contain 12 and eight exclusive load/store instructions. `hot-code.tsv` records each function and `hot-relocations.tsv` enumerates its calls. Tail programs' costs are included in their callers' program-body counters, so entry-only code size does not partition that time.

The compile-time configuration difference is explicit: bd6fae74be `vendor/bpf/Makefile:202` assigns `CILIUM_MAX_LXC_OPTIONS`; the current recipe uses `CILIUM_AGENT_LXC_OPTIONS` with the agent's monitor, CT-report, nodeport and audit settings (`vendor/bpf/Makefile:84-108`). This is an identified version/configuration difference. It is not evidence that a run 17 counter was computed incorrectly, and the retained records do not isolate its share of the historical ratio change. The current map-name lookup binding and hash/per-CPU postprocessing are `main.rs:2437-2505`. Their concrete run 17 sites and final target addresses are absent from the retained log.

## Tetragon

`generic_tracepo` accounts for 50.32% of native program time, followed by the `generic_kprobe_` group (`programs.tsv`, native ID 711 and the 17 eligible kprobe instances). `groups.tsv` records 380.501195/287.853842 ns for the tracepoint group and 661.871286/425.563839 ns for the kprobe group (eBPF/native). Eligible counts are 21/23 overall, including 15/17 `generic_kprobe_` instances. These are thresholded active counts, separate from 288 installations; no missing installation is established by the count difference.

The input `generic_tracepoint_event` is 11116 bytes, 181 named external call sites and 474 stack accesses; its May-source input is 12304 bytes, 210 indirect calls and 385 stack accesses. The installed active tracepoint is 13520 bytes, with a 15960-byte paired original from the post-load log at line 8243. Other functions in that object and LTO are part of the installed closure, so the input entry and installed byte counts describe different artifacts.

The input filter functions `generic_tracepoint_filter` and `generic_kprobe_process_filter` are each 9028 bytes with 103 named external calls, four ordered LSE sites and 175 stack accesses; the corresponding May-source functions are 8140 bytes, four named external calls plus 104 indirect calls, eight exclusive load/store instructions and 176 stack accesses. The manifest's v61 kprobe/multi-kprobe distinction is selected by helper 174 (`tetragon/manifest.json`), so the truncated group is not a single identifiable function. The known CO-RE `thread_pid` source-layout change is documented with 42 exact sites in `../arm64-perf-analysis-20261130/tetragon-thread-pid-offsets.tsv`; it is an input difference, not a measured run 17 cost attribution.

## Optimization locations and blockers

The design's optimization locations are compiler flags and LTO (`kprog/docs/design.md:133-143`), with LTO preserving the checked P's semantics. The remaining ordinary helper call form is address materialization plus BLR (`native_link/src/main.rs:1445-1449,2498`); matching array forms already inline, known hash forms select their concrete callee, and current-task/CPU/tail-call specializations already exist (`main.rs:1453,1472,2405-2429`). This identifies the binding and code-generation locations for follow-up without claiming a measured ns share for each operation.

A direct BL would require the final allocation address. The current arm64 benchmark upload transport has `relocs_path_fmt = nullptr` (`native_loader.cpp:256`), and its common relocation parser accepts only the x86 rel32 kind (`native_loader.cpp:610`). The kernel native-image relocation handler supports arm64 call relocations (`vendor/linux-framework/arch/arm64/net/bpf_jit_comp.c:2074`), but that alone does not add them to the benchmark's debugfs module upload transport. A direct-BL implementation would therefore cross the frozen loader/module boundary; changing just the linker output would fail. No such change is made.

The concrete compile-flag/LTO blockers are the current hook lines `tools/freeze-check:20,27-30`: vendor/bpf, native_link and libnativeloader accept deletion-only changes, and TIMING paths are tested before `opened()` at line 33. `freeze-check.log` is a non-mutating invocation with one synthetic added line at each of `vendor/bpf/Makefile`, `native_link/src/main.rs` and `native_loader_link_schema.hpp`; all three are refused and exit status is 1. The paths and hook are unchanged. No safe dead-code deletion fixing the measured gaps was identified.

The next executable work is the separately assigned historical-source/current-helper-recipe build (`coordinator/cx/rootiprev2/prompt.md`, receipt directory `../arm64-root-i-prev2-20261202/`). Its root can be staged and timed by the coordinator after its own checks. The current-P optimization task needs the coordinator to resolve the specific flag/LTO hook conflict before a production edit. The complete live run 17 link plans and installed code were not retained in the inspected artifacts, so a site-by-site executed helper/lookup attribution remains open. The input call lists and exact measured program groups above are the available boundaries for that work.

## Outcome and checks

- Ten source-host SHA256 comparisons pass; all 114 current P/manifest files and the root's native-link match the run 17 build receipt. The four inspected production source files match that receipt's source commit (`source-state.json`).
- The five app means reproduce run 17. Thirty retained phase samples expand to 114 workload components in `workloads.tsv`; all components return 0. Each original app JSON and shim log is kept with its run id.
- The 24 retained function disassemblies identify current versus May-source instruction counts, atomics, stack accesses and helper representation. Per-phase program counters retain IDs and ambiguous-name groups. The BCC counter decomposition sums to its application mean difference.
- Production lines changed: 0. Tests added: 0. All changes are this result receipt, its read-only audit and source records. Timing runs, guest runs and stock-verifier loads executed by this task: 0. There is no new performance or verifier-acceptance result.
