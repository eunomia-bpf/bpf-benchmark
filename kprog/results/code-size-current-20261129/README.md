# Current image code-size accounting

Coordinator2026-11-29T22:29Z under todo0 2026-11-28T15:52Z. Source/records only; x86 image6e60b13603fd and ARM68ca065d108d remain fixed.

Census totals sum every original/native installed pair, including cold and repeated loaded instances. They use the original code-size-20261129 paired-length reader. Instruction partitions reuse code-size-parts-20261129, with current relaxed/folded tail regions and existing JIT direct-tail/current-task/CPU counterparts recognized.

| ISA | App | Pairs | JIT bytes | Native bytes | Native/JIT |
|---|---|---:|---:|---:|---:|
| x86 | otelcol-ebpf-profiler/profiling | 14 | 167706 | 138316 | 82.48% |
| x86 | bcc/set | 25 | 7965 | 5968 | 74.93% |
| x86 | cilium/agent | 99 | 424727 | 338101 | 79.60% |
| x86 | tetragon/observer | 288 | 2472912 | 2091670 | 84.58% |
| x86 | tracee/monitor | 169 | 2068918 | 1745702 | 84.38% |
| x86 | katran | 1 | 13641 | 10117 | 74.17% |
| arm64 | otelcol-ebpf-profiler/profiling | 13 | 141736 | 103304 | 72.88% |
| arm64 | bcc/set | 23 | 8944 | 9016 | 100.81% |
| arm64 | cilium/agent | 34 | 145248 | 104168 | 71.72% |
| arm64 | tetragon/observer | 91 | 810016 | 673368 | 83.13% |

ARM Tracee/Katran have not closed at this accounting snapshot. Cilium has a native startup timeout and null measured native phase: its row is an installed-size census, not a completed workload comparison. No older-image row fills a missing current observation. The half-code target remains unmet in every observed app census.

The hot-program selection is maximum post-phase BPF time. Tetragon’s actual hot original/native IDs711/712 were loaded after the instruction snapshot, so their receipt lengths are retained with missing instruction evidence. Supplemental rows choose each app’s largest captured paired native body and are explicitly separate from hot selections.

| App / selection | Part | Native bytes | JIT bytes | Excess |
|---|---|---:|---:|---:|
| otelcol-ebpf-profiler/profiling / largest captured native body (supplemental) | remaining_body | 18351 | 13047 | 5304 |
| tetragon/observer / largest captured native body (supplemental) | stack_relative_ops | 4927 | 2605 | 2322 |
| tetragon/observer / largest captured native body (supplemental) | remaining_body | 15317 | 13395 | 1922 |
| tracee/monitor / largest captured native body (supplemental) | identified_inline_helpers | 854 | 255 | 599 |
| cilium/agent / largest captured native body (supplemental) | stack_relative_ops | 3536 | 2985 | 551 |
| katran / hot | stack_relative_ops | 2265 | 1810 | 455 |
| otelcol-ebpf-profiler/profiling / largest captured native body (supplemental) | stack_relative_ops | 4608 | 4218 | 390 |
| cilium/agent / largest captured native body (supplemental) | identified_inline_helpers | 504 | 123 | 381 |
| bcc/set / largest captured native body (supplemental) | stack_relative_ops | 334 | 0 | 334 |
| otelcol-ebpf-profiler/profiling / hot | stack_relative_ops | 429 | 249 | 180 |
| tetragon/observer / largest captured native body (supplemental) | identified_inline_helpers | 559 | 506 | 53 |
| cilium/agent / hot | stack_relative_ops | 132 | 93 | 39 |

Positive part differences identify physical byte excess. Remaining body includes unrecognized lowering and application operations; stack-relative instructions include necessary keys, locals and spills. Neither label establishes redundant work. The largest remaining-body difference is captured OTel perf_unwind_hotspot (original29/native30, 18,424/23,956 bytes). The largest measured stack difference is supplemental Tetragon generic_kprobe_process_event (original357/native358). This physical accounting establishes no unreachable-code deletion. A source-grounded common fix remains in progress.

The first Make run failed because a proof function size was incorrectly required to equal its installed extent after helper expansion and relaxation. Its full stdout/stderr/execution receipt and decoded outputs remain in parts-v1/. The corrected reader uses actual internal CALL targets as function boundaries, preserving proof symbol order and proof sizes separately; parts-v2 Make returned0 with empty stderr. Every native/JIT side partition reconciles to its installed length. Kernel/module helper bodies remain outside per-program length; reserved entry slots remain counted.

Every used installed dump, function list, blob, relocation/map patch record, optimized proof and plan is referenced with source path and raw evidence in parts-v2.json. No benchmark, compiler flag, kernel, image, base or program was changed or rerun. The source fix/test will be staged for the next image after the coordinator’s rotate ends.

Completed ARM batch census (`final-census.json`, Make0/empty stderr): Tracee32 installed pairs total329272JIT/341688native bytes (103.77%); Katran1pair14456JIT/9952native bytes (68.84%). These complete the six ARM app rows without rerunning instruction accounting. Tracee appOK still has zero measured BPF calls in both phases. Original ARM batch ended22:43:29Z/Make0/functionalFALSE/parentFAILED; Cilium startup error and the remaining load/execution gaps are retained in the final ledger.

The captured LPM bindings explain a major part-accounting gap: initial selects-v1 omitted them and therefore is not a reproduction of the installed body (raw results retained). selects-v2 supplies the same frozen values and both recorded LPM names, reproducing the captured optimized function length exactly at22916B, with28typedLPMlookups. The normal conditional-move cost model gives21776B; that flag policy is unchanged in production. The imported LPM wrapper was marked alwaysinline, copying the search into repeated lookup sites. Sourcec65431c7d instead shares one noinline wrapper per key shape, for every app/architecture. A captured-program regression checks28shared calls,77probe-read sites, the map reference, local CALL patching and body size versus the old captured blob. Detached test job2871255 was launched from46ff9e079; actual test and new-size outcomes remain pending. Current images/P/kernel/flags/benchmark remain unchanged.

Regression1 completed23:04:53Z with originalMake2/27testsPASS/oneFAIL. The new test had already checked28sharedLPMrelocations,77probe-read sites and a live pid-map reference, then queried proof-only symbol metadata in kernel mode, where that vector is empty. Original controller/logs and the generated proof bytes are retained. The proof has12774B caller+428B helper=13202B; this is a compiler/proof observation, not an installed length or benchmark result. The diagnostic prints both address-zero source symbols as entry, but actual x86 rewriting already compares section+address and preserves helper saves/returns; no entry-identity production fix was needed. Forward3056decf2 corrects only test accounting to identify internal CALLs from kernel bytes excluding external call relocations and require a shared in-range target with a return. The test-support compiler now rebuilds on its source/header changes. Detached regression2 was launched as2876574; original outcome/newkernel-bodybytes await collection. Both images remain fixed.

Regression2 ended23:13:21Z with originalMake0/all28testsPASS. The captured kernel body is23910→14109B (9801B/40.99% smaller), including one431B shared LPM body at0x356e reached by all28internalcalls. The test also preserved77probe-read sites, the live pid-map reference and a returning callee. Raw kernel bytes, proof functions, compiler/proof stderr and the full test log/controller are retained in lpm-test-v2-code.json and associated files. This is offline compiler/linker evidence: current installed-image sizes and all workload numbers remain unchanged; the per-app half-code target and runtime effects await the next image. Scope/reduction review: production policy remains three lines; fixture/ABI/call checks cover distinct regressions, with no new runtime switch or guard.

The same disjoint-parts method on complete linked bodies (kernel entry/exit wrapper excluded on both sides) gives23910→14109B: Remaining18351→8473B (-9878), stack4608→4254B (-354), a new431B local LPM function, frame20→20B and recognized inline helpers931→931B. The component changes sum exactly to-9801B. CLI re-linking matched the passing regression bytes exactly. shared-parts-v2.json retains every instruction label and relocation, with actualMake0/empty stderr. The first parts run failed only because the older decoder required paths under the checkout; shared-parts-v1 logs/decoded outputs remain, and the reader now also represents absolute scratch paths. No installed length or speed claim follows from this offline comparison.
