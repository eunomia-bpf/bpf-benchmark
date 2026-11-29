# Cilium load observations on retained Spark runs 8 and 9

Coordinator 2026-11-29T03:18Z and 04:17Z orders: retain the frozen baseline measurement and continue item (c) from existing records. The forward correction is `2ad2e7c21`. This analysis uses recipe `966256516` with multiline-error handling `cf3e27380`; `spark-run8-9.json` retains all calls, incomplete calls, native failures, program counters and original-tag groups. The running image and benchmark settings stay as recorded.

Spark run 9 used image `43f4b317480f` / activated root `eb4a16a9e`, the same image as the November 28 TCG check. Its Cilium stats-off and stats-on cases both report app `ok`, with baseline and native data. The [coordinator's run-9 record](../arm64-spark-run9-20261129/README.md) records completion on spark-9773 at 03:49Z. Run 8 is the preceding image, with its original files retained separately.

| Run / stats | Completed native replacements | First `cil_xdp_entry` intercepted load | Median intercepted load | Maximum intercepted load | Completed before measure-start request |
|---|---:|---:|---:|---:|---:|
| 8 / off | 99 | 0.173467 s | 0.093462 s | 542.383561 s | 71 |
| 8 / on | 99 | 0.152868 s | 0.094287 s | 180.862592 s | 72 |
| 9 / off | 64 | 0.974947 s | 1.257885 s | 181.335034 s | 59 |
| 9 / on | 64 | 0.902782 s | 1.247363 s | 181.830893 s | 60 |

The first `cil_xdp_entry` has original eBPF tag `b40241fdea6aac68` in both runs. Its corresponding TCG intercepted load is 20.397107 s. These are complete intercepted syscall intervals: original verifier/JIT, loader context and maps, native compiler queue/compile/link, upload, and stub loading. They establish the observed KVM/TCG difference for the retained cases. Guest acceleration, runtime state and workload duration remain distinct; the intervals supply inclusive load observations rather than a compiler-only attribution.

The maxima require particular care. In run 8 stats-on, `cil_to_host` starts at monotonic 748.913655 s and returns at 929.776247 s; measure-start enters at 929.736083 s. In run 8 stats-off, `tail_handle_sna` starts at 929.950842 s and returns at 1472.334403 s, alongside measure-start/finish requests at 929.885271/1472.255999 s. The run-9 maxima similarly span about 181 seconds and finish near measure-start. The frozen workload has one 180-second warmup and three 180-second measured samples. These workload-correlated waits remain in the timeline, with their stage unresolved. Summing them or labeling them all as compilation would hide that distinction. The existing shim emits both original/native JIT-info lines after the native loader returns, leaving the internal split for the approved phase diagnostics.

The unions of loads that **completed before the measure-start request** are 3.791518/4.041576 s in run 8 off/on and 35.601412/37.349127 s in run 9 off/on. These exclude calls still in flight at that request and therefore cover a subset of startup activity. Socket timestamps mark command entry, including any subsequent scope wait. Actual worker boundaries and compiler CPU time retain their separate meanings.

Run 8 also retains a late native-link failure in each stats segment: `cil_to_netdev` reports `arm64 ADR_GOT ... targets unknown map cilium_percpu_trace_id`. The errors occur 2.488686/2.487098 s after the measure-finish request. Both app files still report `ok`; that status and those post-window failures are both retained. Run 9 contains zero native-loader failure records and zero unfinished calls in these logs. Every active post-phase program ID in all four cases resolves to an installed native ID. The initial reader failure on the multiline stderr is preserved in `spark-first-parse-error.json`; the corrected reader retains the header and every continuation line.

The native per-call increase is concentrated in one identifiable instruction group:

| Stats-on group | Run 8 | Run 9 |
|---|---:|---:|
| `cil_from_contai`, original tag `5aab4cb104333426`, original translated length 1,720 B | | |
| Observed native IDs | 287, 356 | 267, 345 |
| Native calls | 584,590,642 | 402,920,387 |
| Native time per call | 969.439463 ns | 1,314.706528 ns |
| Native JIT length for each observed instance | 2,464 B | 952 B |
| Baseline same-name instances, both 1,392 B JIT / 1,720 B translated | 988.439083 ns/call | 1,081.260789 ns/call |

Both native instances contribute in each run. The baseline row groups the two recorded same-name instances; baseline tags for those directly attached entries are absent from these counter files. The original-tag match comes from the native phase's retained original-program info. Across all installed native loads, all 29 original-tag/type/name/translated-length groups match between runs. Four groups have measured calls in both runs; the other three of those four have only one or two calls and remain in the full report with their observed counters. The large `cil_from_contai` group accounts for the reported native increase while its native code becomes smaller.

This identifies the instruction group and observed code-size change, with causality still open. A kernel eBPF tag identifies instructions while map contents, application context and load-time constants retain their own identities. Several common code changes separate the images; the eBPF per-call values also moved. The retained records therefore support a focused comparison of this group's actual native code and bound context, alongside current compiler/link/upload phase capture. They preserve the measured Tetragon policy-work gap and the frozen baseline; source diagnostics `ce804e2e2` remain available for a later image after the coordinator explicitly closes the rotate.
