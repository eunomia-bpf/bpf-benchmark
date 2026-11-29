# ARM Cilium loading attribution

2026-11-29 coordinator corrections 03:18Z/04:17Z retain the historical baseline scope (`2ad2e7c21`). The newly collected [Spark run-8/run-9 analysis](spark-summary.md) adds inclusive load intervals, workload-correlated waits, post-window failures, and matching original-tag counters from retained records. It preserves the baseline and requires the coordinator's explicit rotate-ended line before any image build.

Following item (c) of the 2026-11-29T01:20Z a–e progress line in the 15:52Z coordinator block. This is an audit of retained records, with no guest, image, source, flag, or benchmark change.

Run `taskset -c 16,18 python3 kprog/results/arm64-cilium-loadtime-20261129/review.py` to produce the per-thread load timeline, overlapping-load union, application-reported template compilation durations, historical checked-path frontend profile, and existing ordinary Spark run 5–8 status inventory. Original records remain in their published archives or existing persistent raw directories. No archive is extracted to another build or source tree.

The ordinary TCG timeout and the historical checked-path 900-second timeout are separate cases. Fine-grained current native LTO/link/upload attribution and the previously reported Spark 900-second failure remain under investigation; old checked compiler profiles do not establish either.

The retained-record review completed on 2026-11-29, recipes `6710bc1fe` and `3ecbb39b5`. `review.json` retains every captured original load, return, native replacement and unfinished load, rather than selecting successful or active programs.

| Record | Observed time or outcome | Interpretation |
|---|---|---|
| Current ordinary ARM TCG, image `43f4b317480f` | 33 completed replacements; one unfinished `cil_to_host` at monotonic 658.418128 s | Native loading continues through startup; app error and missing post phase remain visible. |
| Completed native load intervals | Union 362.464321 s over a 417.316184 s first-start/last-return span; individual inclusive calls 0.248616–31.134811 s | Union counts overlapping threads once. These are whole intercepted loads, **not** compiler or linker measurements. The unfinished call adds no invented duration. |
| Cilium's own BPF compilation | `bpf_host.o` 37.830328896 s; `bpf_lxc.o` 38.688923984 s | These are upstream BPF template compiles, separate from native load-time LTO. Concurrent intervals must not be summed into startup wall time. |
| Historical checked TCG controller 962047 | Frozen 900 s timeout; completed 10 service requests, post phase absent | Its controller explicitly uses `qemu-system-aarch64 -cpu cortex-a57` on the x86 Workspace, not Spark/KVM. |
| Same historical checked host jobs | B C→optimized IR 643.838297 s; B object emission 10.916141 s; native-link 0.142751 s | Measured host-job sums, from the existing `loadtime-attribution.json`; partial completed requests, not a complete wall-time decomposition. This frontend cost predates the decoder-const repair. |
| Historical frontend replay, request 10 | 148.502446 s compiler; optimizer 120.419045 s including SROA 97.043514 s; original IR and whole B object byte equal | Direct evidence of the old checked compiler bottleneck; not evidence that current ordinary native LTO has that cost. |
| Retained ordinary Spark runs 5–8 | Eight Cilium cases: all app `ok`, baseline and post present | These records do not reproduce a 900 s failure. They use earlier roots; current coordinator run 9 is separate and has not been collected here. |

The application tail's wall-clock events show endpoint wait at 221.313320320 s and reload at 602.149026144 s, an observed wait-to-reload interval of 380.835705824 s. The activated binary's existing 330 s deadline was established in the earlier [failure receipt](../native-local-data-20261128/arm-cilium-failure/evidence.json). No timeout is changed here. Shim intervals use `CLOCK_MONOTONIC` ([shim_state.h](../../../bpfopt/shim/shim_state.h)); this report does not subtract shim timestamps from application wall timestamps.

The actual ordinary loading chain explains what is still unmeasured:

1. The shim captures a load, calls the original BPF syscall, then invokes the native loader ([libbpfrejit_shim.c](../../../bpfopt/shim/libbpfrejit_shim.c), lines 578–587). Both `jit-info original` and `jit-info native` are logged **after** the native loader returns ([shim_native_loader.h](../../../bpfopt/shim/shim_native_loader.h), lines 385–418). Their timestamp difference cannot isolate original JIT versus native loading.
2. The loader resolves the manifest and live map/context facts, then calls native-link on a cache miss. Its `native_link_exec_ns` spans the complete child invocation ([native_loader.cpp](../../libnativeloader/src/native_loader.cpp), lines 3197–3206).
3. Native-link may invoke the embedded-IR compiler under the shared `/tmp/kprog-native-frozen-ir.compile` exclusive lock, then extract the optimized proof before finishing its normal kernel link ([frozen_ir.rs](../../x86/native_lab/native_link/src/frozen_ir.rs), lines 30–90). Thus that one loader timer would include compiler queueing, compilation, proof extraction and linking. Serialization exists in the source; these logs do not measure the wait or demonstrate a lock defect.
4. The loader patches maps, uploads native bytes and loads the stub. `LoadedProgram.timings` contains internal durations, but `transfer_loaded_program_to_c_result` transfers only the fd/replaced result ([native_loader.cpp](../../libnativeloader/src/native_loader.cpp), lines 3534–3573). The environment-selected timing writer is entered by `internal::load_checked` ([native_loader_trusted.cpp](../../libnativeloader/src/native_loader_trusted.cpp), line 3291); ordinary `load_from_fd` does not enter it. Setting that variable alone would not recover the missing ordinary-path stages.

No current compiler/linker/lock bug is established by these records, so no common-path production repair is claimed. Item (c) remains open for direct current ordinary-path stage measurements and identification of the earlier Spark 900 s record. This report supplies the retained-record attribution first, without rebuilding the shared image during the x86 rotate. Items (d) and (e) remain available for retained-data investigation.
