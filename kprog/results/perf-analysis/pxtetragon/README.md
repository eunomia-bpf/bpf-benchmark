# Tetragon x86: retained-data performance analysis

Offline receipt for task pxtetragon, 2026-12-02. Inspection started at repository `702e2886de383b1068b2e29d31bf9af893df08f9`. The reported 1.299x repeat, 0.738x rotate and May 2.230x each retain their own run and number.

The May-to-repeat native increase is concentrated in `generic_kprobe_`: **256.079156 ns of the 279.829103 ns aggregate increase**. The 0.738x rotate's increase relative to the preceding 1.240x run is concentrated in `generic_tracepo`: **291.232270 ns of 356.850563 ns**. The retained material localizes these costs and identifies an already-fixed generic map-operation dispatch overhead. It leaves the exact instruction/path responsible for each timed difference unresolved because the timed executions lack installed-code and policy-tail-state captures.

## Runs, lifecycle and counts

All paths in this table are under `corpus/results/`. The table uses the existing May parser: retain each program with `run_cnt_delta >= 100`, then divide summed `run_time_ns_delta` by summed calls. Every phase contains 287 program records and 32 records with positive calls. Counts below mean retained / total, rather than verifier acceptance counts.

| Run | Version | eBPF ns/call | Native ns/call | Per-call ratio | eBPF count | Native count |
|---|---|---:|---:|---:|---:|---:|
| `x86_kvm_corpus_20260529_045551_393389` | May reference | 695.191611 | 311.793609 | 2.230 | 21/287 | 24/287 |
| `x86_kvm_corpus_20261129_031935_123087` | image `4ac11a36f634`, source `989b76dd6` | 794.768437 | 640.994363 | 1.240 | 21/287 | 22/287 |
| `x86_kvm_corpus_20261129_142751_966728` | image `d29537538491`, source `28feb1363` | 736.657608 | 997.844926 | 0.738 | 21/287 | 22/287 |
| `x86_kvm_corpus_20261129_161924_845761` | image `d29537538491`, source `28feb1363` | 768.624565 | 591.622713 | 1.299 | 21/287 | 24/287 |

Each metadata file records stats enabled, three samples, workload duration 180 seconds, and completed status. Each app result is `ok`; all six workload samples per run returned 0. Recorded sample durations across these runs span 180.029?180.121 seconds. The selected workload is `stress_ng_tetragon_policy_hot` in all four app results. Image/source provenance is retained in the existing rotate and regression receipts; May's metadata contains no installed-image digest.

The three November native logs each contain 288 original/native installation pairs. Joining within the same process/thread and checking native ID/name/installed length covers all 287 recorded native rows; the scanned native-loader lines contain zero reported failures. May's retained directory contains `details/apps`, `progress.json` and `result.json`, with no `details/shim-logs` directory to provide that installation join.

The existing [load-activity receipt](../../x86-d295-tetragon-regression-20261129/load-activity-comparison.json) places the final native installation 45.501 / 47.642 / 47.783 seconds before the native measurement-start request in prior / rotate / repeat order. Each has zero traced load intervals overlapping the request window, zero unfinished loads and zero load errors. The later functional diagnostic has a different loading lifecycle; its loading overlap therefore supplies no cause for these three timed cases.

Exact retained counter totals:

| Run | eBPF calls | eBPF total ns | Native calls | Native total ns |
|---|---:|---:|---:|---:|
| May | 3064072110 | 2130117225350 | 5048043737 | 1573947777213 |
| Prior | 2819811636 | 2241097285976 | 3241495616 | 2077780418056 |
| Rotate | 2925570159 | 2155143515173 | 2502106399 | 2496714173922 |
| Repeat | 2834258458 | 2178480674544 | 3356084154 | 1985535611555 |

## Cost against May

These are weighted native groups, using each run's retained programs. May groups use recorded type/name/translated size/installed size. November groups use original type/name/tag/translated size from that run's installation receipts. These group descriptions localize counters; they do not pair attachment instances across runs.

| Native group | May retained instances | Repeat retained instances | May ns/call within group | Repeat ns/call within group | May contribution to aggregate ns | Repeat contribution | Change |
|---|---:|---:|---:|---:|---:|---:|---:|
| `generic_kprobe_` | 17 | 17 | 56.126861 | 698.534521 | 23.098619 | 279.177775 | +256.079156 |
| `generic_tracepo` | 1 | 1 | 662.400962 | 679.255112 | 280.808865 | 305.026638 | +24.217773 |
| `generic_retkpro` | 5 | 5 | 47.930716 | 49.037402 | 7.886095 | 7.418249 | -0.467846 |
| `event_exit_acct` | 1 | 1 | 1251.934426 | 1492.867257 | 0.000030 | 0.000050 | +0.000020 |

May / repeat native kprobe call fractions are 0.411543 / 0.399662. Their installed lengths are 1560 / 1419 bytes; root tracepoint lengths are 12989 / 13643 bytes. These are recorded lengths, rather than a comparison of installed instructions. The eBPF aggregate also differs: 695.191611 / 768.624565 ns per call. The reported ratio difference combines both phases.

A concrete earlier branch defect is preserved in [replay-review.json](../../tetragon-regression-20261128/replay-review.json): the retained **November 26** `generic_kprobe_process_filter` sets `EDX=2` (`PFILTER_CONTINUE`) but jumps at `0x3132` to `0x310a`, the return path, skipping the required index-2 filter tail transfer. Replaying that retained input through the repaired linker targets the expanded tail block (`0x2ce0 -> 0x2c5c`). Commit `2d006f5d8a2b8e1d79f50f0f28cf7ecc888a9be9` preserves the original call's branch destination when expanding helpers. This is a specific historical skipped-continuation mechanism. Its captured witness is November 26, and May's installed instructions/branch hits are absent from the inspected material. Thus it supplies neither an exact May attribution nor a correct shortcut to restore the 56 ns path.

## The 0.738x rotate

| Native group | Prior ns/call within group | Rotate ns/call | Repeat ns/call | Prior to rotate aggregate contribution change | Rotate to repeat change |
|---|---:|---:|---:|---:|---:|
| `generic_tracepo`, original tag `d9601a7cf35a5c65` | 778.078590 | 1429.573529 | 679.255112 | +291.232270 | -334.622052 |
| `generic_kprobe_`, original tag `93c5f592a9cdde6a` | 712.259850 | 875.182478 | 698.534521 | +65.445697 | -71.541095 |
| `generic_retkpro`, original tag `f5ade143c1fe9ba0` | 48.155328 | 49.250375 | 49.037402 | +0.172558 | -0.059028 |

The existing exact-fraction [composition analysis](../../x86-d295-tetragon-regression-20261129/aggregate-composition.json) assigns the prior-to-rotate +356.850563 ns to +357.056826 ns of within-group change and -0.206264 ns of invocation-weight change. Rotate-to-repeat -406.222213 ns splits into -407.057299 / +0.835086 ns. These are counter identities, with tail-reached work included in its root's time, rather than a profile of executed instructions.

The rotate's retained `event_exit_acct` row has 141 calls and 220919 ns. Its contribution to the difference between the aggregate with and without that row is 0.000032062 ns. It accounts for the count difference from 21 baseline rows to 22 native rows, while the costly groups above account for the aggregate movement.

The retained [placement report](../../x86-d295-tetragon-regression-20261129/placement.json) records tracepoint entries at `0xffffffffc0ba8ccc` / `0xffffffffc093dccc` / `0xffffffffc095d7c8`. Prior and rotate both have page offset 3276 and 64-byte offset 12, and both have installed length 13643 bytes. Entry offset alone therefore does not distinguish their different costs. The report's unthresholded row sums differ slightly from this receipt's May-parser totals; each remains attached to its original calculation.

## Captured instructions and the concrete LTO opportunity

[hot-code-review.json](../../x86-d295-tetragon-regression-20261129/hot-code-review.json) compares retained image-518 and d295 **functional captures**, separate from the timed executions. The two 13597-byte root bodies differ at 15 bytes, all in the recorded `this_cpu_off` / `current_task` address operands. Rebinding those two symbols gives byte equality; all 164 relocation offsets/kinds/call names and map-patch offsets/names agree. This receipt rechecked the blob SHA256s and equality directly. The original 4ac startup capture lacks the hot tracepoint; image 518 stays explicitly identified as the available intermediate diagnostic.

The d295 functional capture nevertheless contains a concrete extra dispatch path relative to the ordinary JIT:

| Captured code | Recorded code | Operation call sites | Actual target |
|---|---:|---:|---|
| Ordinary JIT root 707 | 14942 | 40 update sites | `htab_lru_percpu_map_update_elem` |
| Native root 708 | 13643 | 40 update sites | generic `bpf_map_update_elem` |
| Ordinary JIT tail 713 | 26 recorded functions | 1 delete site | `htab_map_delete_elem` |
| Native tail 714 | 10538 | 1 delete site | generic `bpf_map_delete_elem` |

The first native root update is an `E8 rel32` call at installed offset `0x557`, instruction address `0xffffffffc0d839ab`, targeting `0xffffffff9d4b8a50` (`bpf_map_update_elem`). The native tail delete at offset `0x5f1` targets `0xffffffff9d4b8a80` (`bpf_map_delete_elem`). This receipt verified all 82 listed map-operation call sites across the four binaries by decoding the actual displacement and the captured function base, and checked each binary's stored SHA256.

`vendor/linux-framework/kernel/bpf/helpers.c:59?80` implements the generic wrappers with an RCU-state assertion and `map->ops` dispatch. The standard fixed-map JIT binds directly to the matching map operation (`verifier.c:23917?23948`). The loader already requested those map-specific symbols, but its symbol-name cache omitted them. Existing commit **`350a52e232`** retains the ten operation names for LTO binding. This is the design's map/helper binding optimization: it removes generic dispatch on executed matching sites while preserving the operation and arguments.

The existing [linker-stage receipt](../../x86-d295-tetragon-regression-20261129/map-ops-relink-machine.json) demonstrates 40 generic updates becoming direct map updates and one generic delete becoming direct deletion with unchanged paired blob bytes and changed relocation targets. Its machine-fixture sizes are 13550 / 10628 bytes, distinct from installed-code sizes above. Static sites supply no invocation counts or measured speedup. This already-landed fix supplies a concrete route to reducing dispatch work; the retained data do not assign it the 279.829 ns May gap or the 356.851 ns rotate movement.

## Evidence boundary and next step

The existing [tail-state log audit](../../x86-d295-tetragon-regression-20261129/tail-update-audit.json) finds 91 program-array creation headers in each November timing log, but only one logged update, to an empty-name feature-probe map targeting the 20-byte probe program 329. The inspected logs retain no policy-array update/deletion history or live policy-tail target snapshots. Their missing updates leave actual tail state unresolved.

The captured d295 root has zero local CFG cycles; retained tail targets include cycles. Tail jumps are charged to the dispatch root's elapsed time, so zero target dispatch counters do not establish zero tail execution. Functional-capture map pointers identify map objects; they supply neither timed per-CPU element addresses nor physical placement. The inspected timing material retains counters, worker results and November installation metadata, while the code captures belong to separate functional executions.

Further exact attribution needs the original timed installed bodies and bound call targets, policy/program-array contents through each timed window, and executed path/helper/iteration evidence. May additionally lacks the loader join and retained Tetragon stage objects in the named May payload archive (`/workspaces/kprog-raw/paper-tree-untracked/vendor/build/native-bpf/x86/stage` contains the other five apps). A source reconstruction would describe a reconstruction, rather than recover those executions. Continue with any such original retained capture if it becomes available; the current material supports the localization and dispatch mechanism above and leaves the precise timing cause open.

## Inspection record

Production-code lines changed: **0**. Benchmark runs, verification loads, image builds and timing runs started: **0**. Repository output: this receipt. Raw analysis scripts, full per-program rows, input hashes and execution logs remain in `/workspaces/kprog-raw/pxtetragon/` (`read_retained.py`, `retained.json`, `read_retained.log`, `check_static.py`, `static.json`, `check_static.log`). Both static readers completed with exit 0 on CPU 19. The exact retained parser's `bpf_aggregate` function independently matched all eight phase totals and counts.

SHA256 of each run's `details/apps/tetragon__observer.json`:

| Run | SHA256 |
|---|---|
| May | `31e7024c572a94a0b98878c5ed018312cb9fc01da30a761ca0694f2b0b6cb55d` |
| Prior | `f04824fa5acea36bcb112ee4b34c1f1543e02996b5caae9c1d24406c835a4d50` |
| Rotate | `ef3223462a586db83b4416c9e7864b6c1f50703a350410aacb730779eb00a39b` |
| Repeat | `38102beec0c3e94de86347788bbe6d258c0ffeb32d92b299ac663730cf6fcdd9` |
