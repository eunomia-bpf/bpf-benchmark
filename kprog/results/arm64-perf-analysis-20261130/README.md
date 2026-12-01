# ARMPERF: retained arm64 run 11 versus x86 d295

Receipt-only analysis requested 2026-11-30. No timing, verification, guest, image, compilation, or Spark job is started. Performance source and settings are unchanged.

## Counter ledger (step 1)

`program-counters.tsv` contains all 2,203 per-program phase records, including zero-run and below-100-run records, for all six applications on both architectures. IDs, raw time, raw count, installed length and bytecode length are retained. Every native row is bound to a same-thread original/native load-info pair; original BPF tag/length and the original-info log line are recorded. All native rows have a pair. Source logs also have SHA256 in sources.tsv. `sources.tsv` identifies the exact 12 input JSON files and their SHA256. x86 Tetragon uses the explicitly selected same-image repeat, not the slower original rotate segment. `app-totals.tsv` reproduces every published reference number within its 0.1 ns rounding; the included flag follows the existing May 29 parser's >=100 runs per phase. A zero count has no per-call estimate.

`program-groups.tsv` puts both architectures' counters beside each other by name/type, with instance counts. Repeated 15-character kernel names are **groups**, not established individual matches. The per-phase ledger preserves every instance independently. `name_ordinal` is only a display ordinal in ascending kernel ID order, not a cross-phase or cross-ISA identity. In particular, Cilium endpoints and Tetragon repeated probes cannot safely be paired just by ID order. The same limitation applies to Tracee raw-entry/raw-exit and BCC's two opensnoop and capable programs; their counters remain distinct in the full ledger.

Reproduce offline: `python3 kprog/results/arm64-perf-analysis-20261130/counters.py`. It reads only the selected existing receipts and writes these compact tables. It checks all 24 phase means against `timing-summary-20261129/runs.tsv`.

| Program or explicit name group | arm64 eBPF/native ns | arm64 ratio | x86 eBPF/native ns | x86 ratio |
|---|---:|---:|---:|---:|
| BCC sys_exit | 76.09 / 93.46 | 0.814 | 100.84 / 88.44 | 1.140 |
| BCC sys_enter | 102.63 / 103.34 | 0.993 | 84.67 / 84.65 | 1.000 |
| BCC sched_switch | 156.48 / 142.69 | 1.097 | 118.61 / 96.63 | 1.227 |
| BCC sched_wakeup | 115.35 / 120.80 | 0.955 | 99.00 / 92.29 | 1.073 |
| BCC fentry_vfs_open | 26.73 / 32.93 | 0.812 | 42.46 / 40.91 | 1.038 |
| Cilium cil_from_contai, two active instances | 1036.79 / 1082.06 | 0.958 | 715.90 / 551.95 | 1.297 |
| Katran balancer_ingres | 178.81 / 186.78 | 0.957 | 196.87 / 163.85 | 1.202 |
| OTel native_tracer_e | 292.29 / 290.48 | 1.006 | 3168.74 / 3088.50 | 1.026 |
| Tetragon generic_kprobe_, repeated probes | 635.41 / 426.93 | 1.488 | 962.63 / 698.53 | 1.378 |
| Tetragon generic_tracepo, repeated probes | 338.06 / 258.08 | 1.310 | 824.90 / 679.26 | 1.214 |
| Tracee trace_sys_enter | 509.23 / 286.13 | 1.780 | 410.58 / 149.35 | 2.749 |
| Tracee trace_sys_exit | 445.62 / 263.26 | 1.693 | 404.25 / 153.79 | 2.629 |
| Tracee tracepoint__raw, two active programs | 376.50 / 352.55 | 1.068 | 354.98 / 156.42 | 2.269 |

BCC sys_exit accounts for 39.66% of native measured program time and 43.76% of calls. Its 17.37 ns extra cost explains most of BCC's below-one result; sys_enter accounts for another 43.86% of time with essentially no gain. Katran has exactly one measured program. Cilium's only >=100-run programs are two cil_from_contai instances: baseline IDs144/176, 942.83/1129.37 ns; native IDs279/337, 1117.50/1047.82 ns. Instance correspondence is not inferred.

Tracee native raw-exit (ID209) alone takes 39.96% of native time at 562.35 ns, versus baseline ID21 at575.60 ns (29.65% baseline time); the run11 original-info pair carries tag63696dbb67b3069f at shim-log line549. The earlier tracee-entry-resolution.json binds that tag uniquely to tracepoint__raw_syscalls__sys_exit by the kernel BPF-tag algorithm. Baseline ID21 is a name/type/304-byte shape match; its counter record has no semantic tag. The other raw program IDs18/203 is177.52/142.88 ns. OTel's baseline is already about10.8 times faster on arm64 than x86: the between-ISA speedup comparison cannot be interpreted as identical dynamic work or identical host conditions. Tetragon is not generally worse on arm64: its selected aggregate1.389x exceeds x86's1.299x.

## Installed-code evidence boundary

The copied run11 directory has87files (JSON and logs), no installed instruction dump, optimized cache blob, proof or link plan. The coordinator-provided staged P objects exist at `/var/tmp/kprog-tmp/coord-arm-natives/root.run11-20261129/artifacts/user/native-bpf/arm64`. They are **pre-load P**, not installed native code. Earlier `code-size-parts-20261129/REPORT.md` independently records the same ARM instruction-evidence gap in its older captures. A coordination request asks for existing Spark-side run11 installed/cached evidence; no new run is requested. Source-level candidates below must not be presented as measured installed instructions or a quantified runtime cause.



## Ranked costs and design defects (step 2)

`ranked-programs.tsv` ranks all counted arm64 name/type groups by `w_native * (native_ns - ebpf_ns)`. It also records the invocation-mix term `(w_native - w_ebpf) * ebpf_ns`, where w is the fraction of counted calls. BCC sys_exit contributes7.600868ns under the native mix to the total8.553707ns regression; sys_enter adds0.311377ns. Cilium's group adds45.262080ns and Katran's single program7.966995ns, with zero group-mix term. Truncated-name groups are not individually paired.

`findings.tsv` names the evidence, design sentence and general correction. Two confirmed source/design defects have different historical scopes:

1. **Tetragon CO-RE flavor offsets, runs5-8.** 42sites across42objects use96bytes for task_struct___local.thread_pid, versus2360 in runs9/11. `tetragon-thread-pid-offsets.tsv` verifies every site in roots5,6-7,8,9,11 with object hashes, raw instruction words and shifted addresses. Examples: generic_kprobe_process_filter at text0x89c0 and generic_tracepoint_filter at0x7d80 change `add x9,x21,#0x60` to `#0x938`. bpf_task.h:49-59 casts a real task to the flavor struct before the CO-RE read. The flavor layout's96 is not the kernel member offset. Independent canonical ELF BTF reads thread_pid2360 and cgroups3280;2360 is **not cgroups**. Existing run8/9 reports record the same kernel Image eb774da0. `kernel-BTF-offsets.tsv` identifies the present canonical BTF by SHA; it is not claimed as a separately retained run11 BTF. The general correction is one target-BTF answer path for every producer, including flavor structs, as the later common header route supplies. The defect is corrected in run11 P and does not explain its current slowdown. No per-app field workaround is proposed.

2. **Tracee map identity discarded at agreeing ARM joins in the reference linker.** efda1c107 main.rs:2185-2191 clears all map facts at every branch target. Retained run11 trace_sys_exit P is6144B, byte-identical to the run9 captured function: PID-filter outer lookup+0x39c returns an inner map, saved inx25 at+0x3a4; paths+0x3dc/+0x3f4/+0x404 preserve it and join+0x410; lookup+0x424 receivesx25. Blanket clearing defeats direct map binding despite agreement on every path. The existing arm64-map-joins-20261129 report records the negative actual-ELF regression and later incoming-fact meet correction. Its captured.json records24tests passed with the canonical linker unchanged. No test is rerun here. The correction exists after the reference source; installed run11 descriptors/call sequence, dynamic frequency and timing benefit remain unobserved. This longer trace_sys_exit is distinct from the short raw-exit wrapper.

## Static mechanisms and limits

`static-P-metrics.tsv` covers11selected pre-load functions: SHA256, bytes, static exclusive loops, stack pairs/accesses, calls and selects. Full disassembly stays on container scratch with hashes; `code-evidence.md` retains small excerpts. Stack accesses include useful locals/keys; they are not automatically spills. These are not post-LTO instruction or dynamic-work counts.

- **BCC atomics:** sys_exit P has an acquire/release `ldaxr/add/stlxr/cbnz` count loop at object0x1e0-0x1ec, plus a latency loop. fentry_vfs_open has a relaxed `ldxr/add/stxr/cbnz` loop and no original-P callee-save pair; handle_switch has another exclusive loop. Reference ARM flags use baseline target plus-mtune=neoverse-n1/-mno-outline-atomics/-ffixed-x26, while x86 uses-march=native. The stock ARM JIT selects STADD/LDADDAL if the guest exposes LSE. Installed JIT bytes remain absent; step5 adds a retained companion boot-probe LSE feature receipt, which supports but does not itself show the exact timed per-site instruction. The earlier atomic-conclusion.json records why+lse was not adopted: frozen functional Cortex-A57 lacks it. This is a concrete capability/codegen asymmetry, not an established semantic bug, measured cause or authorization to change settings/weaken ordering. Selected Katran/OTel/Tracee entries have no exclusive loops; this explanation does not transfer to them.

- **Native ARM entry frame:** run11 source records kernel83e0fabe355d6cf682ba9ce2bb575f1ee1214a16. Reading that revision confirms unconditional five STP/five LDP for x19-x28 in the native path; ordinary JIT follows register use. This is40instruction bytes/80stack bytes of preservation before other entry work, even for small BCC P with no callee-save use. Installed fentry_vfs_open160Bvs88B JIT, sys_enter224vs184, raw-exit368vs352. The linker strips original-P pairs only for x19-x22; larger pairs can remain, e.g.Tetragonx24/x23. Existing size REPORT records8/16B NOP predictions for Tracee/Tetragon. But native tail lowering restores the five pairs fromSP=x26-80. The extra preservation is a source-contract candidate against ordinary native execution, not an independently removable40B or demonstrated ABI failure. A general correction must consider entry/local-call/tail-transfer ABI together.

- **Tail calls and helper binding:** raw-exit P is132B but installed native368B, and its variable-key sys_exit_init_tail can include target work in the measured time. Its575.60/562.35ns is not a wrapper-only cost. Supplemental x864ac disassembly shows live-patched JIT constant tails versus generic native bounds/slot/null work; this is not arm64run11 or exact d295 evidence. Live program-array updates must be preserved. ARM already has current-task/CPU inline lowering, so a P helper relocation alone does not establish a runtime helper call.

- **Flags:** all apps share ARM O3/ISA/atomics/x26 policy. Tetragon-fms-extensions and app macros/includes provide compatibility. Katran's separate variable shares O3/architecture flags and adds warning suppression. No app-specific performance-flag defect is established. Existing common-flags reports already reject the proposed early-if-conversion change on retained BCC/Cilium/Katran IR; no probe is repeated.

## Per-application disposition

- **OTel:** only native_tracer_entry is hot. Both architectures show little gain; the10.8x cross-ISA baseline-time difference already exists on eBPF. Frame/tail lowering merit inspection; no arm64-only semantic defect or unwind-path equivalence is established by the available receipts.
- **BCC:** exit accounts for most of the below-one result, entry gives almost no gain, open/wakeup regress less, switch improves. Exclusive loops and fixed frames are concrete candidates. Generic fallback is not established by P helper relocations. The earlier run10/11 report leaves sys_exit84.889->93.463ns with the same504B causally open.
- **Cilium:** two from-container instances supply all counted work. The earlier local-callee named-lookup restriction was fixed by976e15e94 before run11; it explains earlier source behavior, not an outstanding run11 defect. Endpoints and installed descriptors are absent: the45.26ns gap is localized but not assigned a cause.
- **Tetragon:** arm64's1.389x exceeds the selected x861.299x. Generic kprobe group improves1.488x and hot tracepoint group1.310x. Historical flavor offsets are wrong in5-8 and corrected in11. Repeated probe identities remain explicit.
- **Tracee:** raw exit and trace_sys_enter/trace_sys_exit dominate the smaller gain versus x86. Raw exit's variable tail target can dominate inclusive time. The reference-source join defect applies to longer trace_sys_exit. Corrected CO-RE makes stronger5-8numbers an inappropriate goal. Run10->11 raw_exit316.579->562.353ns and target trace_sys_exit364.949->263.259ns move oppositely: equal lengths or generic noise do not establish a cause.
- **Katran:** one ingress program supplies all7.97ns regression. Native9952BvsJIT14456B shows size reduction does not guarantee speed. Its selected P has no exclusive loop. Actual map binding/path still needs installed data. Supplemental x864ac native jhash272B versus JIT subprograms776B does not support a blanket larger-native-hash-helper explanation.

## Completion boundary

Counter localization, source-contract review and historical Tetragon offset audit are complete for the available evidence. Exact installed arm64 native/JIT comparison depends on existing Spark-side dumps/cache artifacts requested in COORDINATION.md. No runtime helper, spill, veneer, actual-LSE or speedup claim fills that gap. The six exact x86 timing-reference code pairs also cannot be replaced silently by older4ac dumps. The1.085x arm64 versus1.330x x86 ratio gap is measured; full causal attribution remains open. No performance source, workload, image, build or process changed.


## Split truncated names and preserve input provenance (step 3)

The resume file was empty and coordination contained no newer order after the previous step. This step continues with retained counters and objects only. `split_shapes.py` reads the committed ledger and the existing Tracee BPF ELFs; it does not invoke a compiler, linker, verifier, guest or program. `focused-shapes.tsv` separates26 ARM/x86 BCC/Tracee rows by name, type and original translated length. Each native row retains original tags and load-log lines. Baseline correspondence is a **shape match** because baseline tags were not recorded. Duplicate attachments within a shape are still grouped; source identity is not inferred from ID order.

| Focused shape | ARM eBPF/native ns | x86 eBPF/native ns | Interpretation |
|---|---:|---:|---|
| Tracee smaller raw wrapper (ARM248B/x86264B original translated length) | 177.52 / 142.88 | 214.33 / 132.36 | Modest remaining native-time difference |
| Tracee larger raw wrapper (ARM304B/x86320B) | 575.60 / 562.35 | 495.64 / 180.48 | Most of the raw-name group's cross-ISA gap |
| BCC tracepoint__sys,240B shape | 95.83 / 98.55 | 79.90 / 65.72 | ARM regresses slightly; x86 improves |
| BCC tracepoint__sys,792B shape | 267.96 / 275.27 | 1443.81 / 1273.47 | Large baseline difference already exists; avoid a pure compiler-cost interpretation |
| BCC kprobe__cap_cap,232B shape | 86.02 / 85.46 | 66.36 / 67.93 | Short and long shapes must not be conflated |
| BCC kprobe__cap_cap,616B shape | 197.76 / 191.37 | 357.33 / 336.44 | Both ISAs improve modestly |

The two BCC tracepoint shapes have identical native original tags across ISAs: faeb442ee60dc635 for240B and ae739a47b4daed15 for792B. The capable-probe tags differ by ISA. Baseline tags and attachment identities remain unavailable; even equal native original tags do not establish identical maps, inputs or dynamic work.

`tracee-native-contributions.tsv` partitions every counted native Tracee record exactly. Contribution means `program_time / all_counted_Tracee_calls` in that architecture's own phase, not the program's own per-call mean. Its native means296.272425ns ARM and148.905079ns x86 differ by147.367346ns:

| Native portion | ARM contribution ns | x86 contribution ns | Difference ns |
|---|---:|---:|---:|
| Larger raw shape | 118.396495 | 38.198266 | 80.198229 |
| trace_sys_enter | 60.277876 | 31.609969 | 28.667907 |
| trace_sys_exit | 55.425902 | 32.550185 | 22.875717 |
| Smaller raw shape | 30.100275 | 28.014185 | 2.086090 |
| All other counted programs | 32.071877 | 18.532475 | 13.539403 |

The larger raw shape contributes54.4% of this difference; it plus trace_sys_enter and trace_sys_exit contributes89.4%. These are exact counter partitions before display rounding. Different invocation mixes and different host/runtime paths remain in the comparison. These percentages are **not** a fraction caused by an ISA/compiler defect and are not an isolated improvement prediction. Tail-target execution can remain inside the raw wrapper's measured time.

The ARM larger raw shape is independently resolved to tracepoint__raw_syscalls__sys_exit by semantic tag63696dbb67b3069f; smaller is entry/tag0de68a30ef7f7a4c. `tracee-current-ELF-provenance.tsv` recomputes the kernel-style map-normalized tags from the current retained ELF and records whole-object hashes. Both ARM symbols match the timed native originals. The current x86 ELF produces tags3c549bd941f8fb07/906a0edf2aca156a, which do **not** match timed tags42088bd94d9b148c/805bc16b4b998d1f. Therefore this step labels the x86 raw portions by relative bytecode shape and does not claim exact source-symbol correspondence from that ELF. The mismatch may involve object version or target CO-RE relocation state; no cause is inferred. ELF symbol size and post-verifier translated length are distinct stages and need not match.

This provenance result narrows the existing artifact dependency: exact x86 raw-wrapper source comparison needs retained load inputs/BPF ELF or installed dumps matching42088bd94d9b148c and805bc16b4b998d1f, in addition to the outstanding ARM installed/proof/plan evidence. Only already-existing evidence is requested. No new runtime capture or production correction is justified by this step alone.

## Fixed-callee call lowering (step 4)

With no newer resume order or artifact locator, this step traces the reference call path and reads selected retained P relocations. `call_lowering.py` reads ELF metadata and `git show` source text only. `helper-call-sites.tsv` records542 CALL26 relocation sites in the11previously audited functions; `helper-call-summary.tsv` partitions them by source lowering. These counts include cold branches, debug paths and work later LTO can remove. They are neither dynamic calls nor a census of installed code or every reachable callee.

`call-lowering-sources.tsv` pins the source hashes and line anchors to reference efda1c107 and its recorded kernel83e0fabe355d6cf682ba9ce2bb575f1ee1214a16:

- ARM main.rs:1429-1434 builds a constant address inx10 with arm64_mov_imm64_sequence and appends BLRx10. The helper address is already known; this is a fixed-callee indirect instruction, **not** runtime helper-ID dispatch or evidence of wrong map binding.
- ARM rewrite result at main.rs:2804 returns an empty ordinary relocation vector. Loader invoke_native_link requests the relocation file and uploads that output; there is no ordinary call relocation from this ARM rewrite for the kernel to shorten once it knows the installed PC.
- x86 HelperCallRel32 retains a fixed target in a sideband relocation and emits a direct relative call patched at executable placement.
- The reference ARM kernel's should_emit_indirect_call at line214 and emit_call at247 choose a direct BL when the target is within the architectural128MiB branch range; otherwise they use address materialization and BLR. The same recorded kernel also supports BPF_NATIVE_RELOC_ARM64_CALL with a range-safe long-call case. Its presence does not prove that the ordinary ARM native-link path emits that relocation: the reference result above is empty.

This is a concrete common linker **codegen-policy asymmetry**, recorded asC3 in findings.tsv. It is not a memory-safety or binding-correctness defect. The design's compilation step3 binds helpers/maps and compares native LTO with kernel do_misc_fixups/JIT. A bound fixed callee can still be called indirectly without violating semantics; the opportunity to use direct calls depends on final placement. A general correction, if later authorized, would preserve target identity to placement, choose direct BL only when in range, and retain a range-safe long call otherwise. It needs no application/program selector. No frozen source or relocation protocol was changed here.

| Retained P function | Ordinary external sites before further LTO | Lookup-plan-dependent sites | Current-task sites inlined by linker | Tail sites inlined by linker |
|---|---:|---:|---:|---:|
| BCC sys_enter | 4 | 0 | 0 | 0 |
| BCC sys_exit | 4 | 3 | 1 | 0 |
| BCC handle_switch | 6 | 4 | 0 | 0 |
| BCC fentry_vfs_open | 0 | 0 | 0 | 0 |
| Cilium cil_from_container | 16 | 6 | 0 | 3 |
| Katran balancer_ingress | 16 | 66 | 0 | 0 |
| OTel native_tracer_entry | 41 | 20 | 1 | 2 |
| Tracee raw syscall exit | 0 | 1 | 2 | 1 |
| Tracee trace_sys_exit | 17 | 33 | 5 | 0 |

Tetragon's two selected functions and CPU/local-call categories are in the summary table. A map lookup can become inline array code, a typed fixed callee, or a generic helper according to its actual plan. Thus lookup counts are not generic-dispatch counts. Likewise ordinary external counts are not surviving fixed-call counts: for example OTel includes27 trace_printk source relocations, and BCC sys_enter includes the filter_cg branch. Neither is assumed live after frozen-global folding.

The high-priority negative inference is useful: the short Tracee raw-exit P has zero ordinary external call sites. Its two current-task calls have explicit inline handling; tail dispatch has explicit inline handling; its map lookup lies in the compatibility branch shown in code-evidence.md. Therefore ordinary helper-call instruction overhead **in that wrapper** is not an established explanation for the dominant80.20ns contribution gap. Target work remains inclusive and unobserved, and the map branch's frequency is not recorded. Similarly C3 does not explain BCC fentry_vfs_open, which has no call relocation. Their atomic/frame/tail-target candidates and missing installed artifacts remain separate.

No actual run11 native/JIT call span or final selected call instruction is observed. Do not infer that a particular call was in range, that the kernel used BL, or that shortening would deliver a measured benefit. This step adds source-level applicability and excludes an overbroad explanation; it does not close the full runtime cause.


## Target-kernel per-CPU semantics and boot features (step 5)

This step reads reference source, existing map-create logs and the retained run11 companion boot probe. It executes no target program or new guest/check. `percpu-source-evidence.md` and `percpu-sources.tsv` pin source excerpts/hashes to efda1c107 and recorded kernel83e0fabe355d6cf682ba9ce2bb575f1ee1214a16.

**VHE-conditional source correctness gap (F3):** ARM native-link's PerCpuArray template (main.rs1506/1539) and PerCpuHash postprocess (1558/1595) unconditionally add the value read fromTPIDR_EL1 to the per-CPU allocation pointer. The same recorded kernel selectsTPIDR_EL2 when ARM64_HAS_VIRT_HOST_EXTN is active: bpf_jit_comp.c505-509 and1258-1264; asm/percpu.h sets/reads the register with the same alternative. Thus, when executing on a VHE kernel requiring the EL2 per-CPU offset, the EL1-only template does not implement the target kernel's per-CPU value-address operation. This is a target-mode correctness condition, not an intrinsic cost of ARM64 or a measured run11 defect.

The recorded kernel already has BPF_NATIVE_RELOC_ARM64_PERCPU (2067-2073) to select the appropriate MRS opcode at load time. The reference ARM rewrite returns an empty ordinary relocation vector, so these hard-coded template words do not acquire that kernel-selected patch through this path. A general correction would use the existing active-kernel relocation/primitive consistently for both templates, preserving per-CPU pointer semantics without application selectors. It is a finding only; no native-link, loader, kernel or flag change was made.

Scope is precise. Loader configure_lookup_site_for_shape maps type6 to PerCpuArray and type5 to PerCpuHash. Type10 LRU_PERCPU_HASH instead calls the kernel's LRU-percpu operation; it is not the hard-coded postprocess above. The reference shared C per-CPU-array routine in inline_array.py82-91 calls bpf_this_cpu_ptr(base), which already delegates CPU-address translation to the kernel. That route must not be incorrectly included in the EL1-only finding. Actual selected run11 lookup descriptors and post-LTO instructions are still missing, so no per-program exposure count is inferred from source sites alone.

`percpu-map-receipts.tsv` groups50 name/type/shape create-receipt groups with source-log locators; `percpu-map-summary.tsv` reports the observed events:

| ARM app | PERCPU_HASH creates | PERCPU_ARRAY creates | LRU_PERCPU_HASH creates (separate kernel-call class) |
|---|---:|---:|---:|
| OTel | 0 | 3 | 0 |
| Tetragon | 3 | 829 | 5 |
| BCC | 0 | 0 | 0 |
| Tracee | 0 | 16 | 0 |
| Cilium | 1 | 8 | 1 |
| Katran | 0 | 8 | 0 |

These are whole post-load logs and can include repeated instances; they are not hot lookups, program counts or successful typed-link selections. For example Katran's retained per-CPU arrays include stats/reals_stats, and OTel includes per_cpu_records/metrics. BCC has no per-CPU creates in this retained log; these receipts do not support attributing its dominant sys_exit regression toF3.

**New environment evidence refinesC2:** arm64-boot-feature-evidence.tsv records two exact lines and the full-log SHA256 from arm64-spark-run11/spark-9773/logs/kvm-boot-test.log:

- line104: CPU: All CPU(s) started at EL1.
- line119: CPU features: detected: LSE atomic instructions.

The EL1 boot evidence does not establish VHE exposure for the timing run, soF3 is not assigned as a cause of its ratio. The LSE detection supplies the previously missing capability evidence for the companion run11 environment: on such a kernel, the recorded JIT atomic selector chooses the LSE path, while the baseline-ISA native producer emits the retained LL/SC loops. This strengthensC2's codegen-asymmetry diagnosis. It still does not supply every timed guest's capability state, the installed instructions, dynamic loop frequency/contention, or a cost/speedup measurement. Reading this old probe is not a new boot/check, and no timing was launched.

The installed ARM native/JIT/proof/plan dependency remains. F3 separates a real conditional target-kernel semantic mismatch from the lower ratios measured in the EL1-supported environment; it must not be reported as the explanation of the1.085x result.

## Small BCC entry: provenance, mask use and duplicate return work (step 6)

The current retained vfsstat BPF input resolves to semantic tag88848b4f70304f6c, exactly the original tag paired with run11 native fentry_vfs_open ID131 (load-log line266). Its baseline ID24 has the same unique name/type/48B shape, without a recorded baseline tag. `bcc-atomic-input-provenance.tsv` records the object hash and match; `vfs-open-BPF-input.tsv` retains all six input slots and their map-normalized tag bytes. The normalization distinguishes ordinary map FD from global-data map-value relocations; the kernel's tag routine zeroes the two immediate halves but keeps that pseudo-source kind.

This input has only constant1, a stats map-value pointer, atomic64 ADD at offset24 with no fetched result, constant0 return and exit. It uses no BPF callee-saved register or frame pointer and has no helper/tail call. Retained native P is36B, with the relaxed LDXR/ADD/STXR/CBNZ loop, no callee-save pairs, and no calls. Measured per-call means are26.728177ns eBPF and32.928829ns native, at98,385,064 and62,626,632 calls. Installed lengths are88B and160B. The source-probe LSE evidence from step5 supports examining STADD versus this LL/SC loop; it is still not a per-site installed-instruction capture.

**C1 is now a more precise source-contract finding:** the recorded ARM kernel's only callee_saved_mask read is in find_used_callee_regs at385. Its only caller is the non-native/non-exception branch of push_callee_regs at451; native entries take the unconditional five-pair branch at443 instead. Consequently the mask does not govern preservation for an ordinary ARM native entry, even when this P would yield mask0. Native push also forces fp_used, causing a BPF-frame-base move. In contrast the recorded x86 native path explicitly translates native->callee_saved_mask into callee_regs at3800-3801 and passes it to push/pop at3811/3819. This is a real source-policy difference, not an assertion about ISA-required save counts. ARM tail lowering's fixed80B layout still makes isolated removal unsafe. Any later general correction must coordinate mask, frame setup and tail/return ABI together, without app-specific policy.

**C4: redundant return-value transfer in the composed reference path.** ARM native-link defines A64_MOV_X7_X0=0xaa0003e7 and ends its linked blob with that move at the common return trampoline. The recorded kernel then copies the blob and emits A64_MOV(1,bpf2a64[BPF_REG_0],A64_R(0)) at2127. Its register map binds BPF_REG_0 tox7, so this is the same `mov x7,x0` again. There is no optimizer between those emitters. On the ordinary return route, the second transfer has no new value to transfer. This is redundant source-composed work, not a memory-safety failure; a timing cost is not measured. A general cleanup would give one layer ownership of this ABI transfer while preserving the verified P/proof and kernel return contracts. No source change was made. `small-entry-source-evidence.md` and `small-entry-sources.tsv` pin both sides to the recorded revisions.

`small-entry-size-accounting.tsv` keeps observed lengths distinct from source subsets and a conditional model:

- The observed size difference is72B.
- For an ordinary non-exception entry with this six-slot input, the source adds40B of native five-pair preservation absent from the stock used-register set,4B of forced BPF-frame-base setup, and4B for the second return-value move. These48B are source-derived subsets, not a measured installed partition.
- The remaining24B is an arithmetic residual, not a category proven by disassembly.
- One consistent source model leaves the9-instruction native P unchanged, applies the recorded GOT-to-literal/NOP rule, appends alignment/literal/return-trampoline bytes, giving52B. An LSE JIT body with a three-instruction address materialization is28B. Their24B difference reconciles the residual. **Those final-body assumptions are not observed:** post-LTO re-emission and the actual installed address-materialization length are unavailable. Matching the total length is not proof that this is the installed partition, and none of the byte arithmetic establishes a6.20ns cost attribution.

This small case excludes generic helper dispatch and VHE per-CPU translation as blanket explanations: there is no helper or per-CPU map operation in its input. Fixed entry work and atomic lowering remain applicable source mechanisms.

The same provenance pass also reports a negative result for the current syscount BPF ELF: sys_exit normalizes tod33812c402c1ddb2, whereas the timed original is0704c0b615b10245. It must not substitute for that original when analyzing the dominant17.37ns program regression. This does not invalidate the timing receipt or the separately retained run11 native P. Existing exact input/code matching0704c0b615b10245 is now part of the artifact request; no new run is requested. Installed ARM native/JIT bytes and plans remain the main dependency for causal closure.

## C2 pre-build target decision after coordinator20:32Z (step 7)

The newest coordinator order makes confirmed ARM-only fixes and accepted Spark roots the lane's next delivery. It withdraws the earlier no-ARM-experiment interpretation, keeps x86 code atd29537538491 frozen, and asks first to show the Spark-compatible flag set and hot-program effects before a build. The active user turn still explicitly prohibits runs/checks/guests/images/Spark jobs. This step satisfies the pre-build analysis: no compiler, build, image mutation or runtime job was started, and no root is claimed accepted. Coordinator-run ARM13 and PERF verification remain untouched.

**Concrete common Spark target:** add `-march=armv8-a+lse` to the existing ARM policy for every app, keeping `--target=aarch64-linux-gnu -O3 -mtune=neoverse-n1 -mgeneral-regs-only -mno-outline-atomics -ffixed-x26` and the other existing ABI/optimization flags. This declares the baseline ISA plus the LSE capability actually detected in the retained Spark companion guest. It is a common architecture contract, not an app selector or a CPU tuning sweep. `-mtune=neoverse-n1` alone does not enable LSE. Do not use-march=native for cross-compilation on the x86 Workspace, and do not substitute-mtune=cortex-x925: the retained Clang18 compiler receipt rejects that tune.

The machine distinction is explicit in the unchanged source. `kprog/perf/one-image-arm64/spark-rotate.sh` uses KVM `-cpu host` on the Cortex-X925 CPU set; its retained boot probe detects LSE. `one-image-arm64/Makefile:99` instead uses Cortex-A57 for its local QEMU route. A common+lse ARM product is suitable for the evidenced LSE-capable Spark machine and **does not retain A57 execution compatibility**. No local-A57 success is claimed for it, and no framework CPU/benchmark setting was silently changed. Coordinator20:32Z specifically puts this build-target discrepancy in scope. Accepted-root functional/verification receipts must come from the intended Spark route under that order; this report does not provide them.

**Prior compiler evidence already exists:** atomic-probe.json recorded Clang18 return0 with precisely-march=armv8-a+lse added to the baseline flags, producing LDADDAL/LDSETAL/LDCLRAL for the fixed add/or/and fixture. The same receipt records those operations accepted by the existing decoder. `lse-prior-compiler-evidence.tsv` pins that old receipt and command. Nothing was recompiled here. It is fixture/codegen-capability evidence, not a new app build, stock-verifier verdict or proof that every possible LSE operation is supported. The earlier whole112-object census contained only add/or/and; XOR/exchange/CAS were separately unsupported model cases and must not be invented as current catalog regressions.

**Fresh retained hot-IR applicability:** lse_prebuild.py disassembles only the embedded bitcode from nine already retained run11 P objects using llvm-dis; no machine-code generation occurs. `lse-hot-functions.tsv` ties the result to bitcode/IR hashes and the earlier P exclusive-loop census. `lse-retained-module-atomics.tsv` preserves30 source atomic sites across these nine modules, including cold/helper functions. Embedded IR precedes final inlining, so both direct-function sites and a direct-call closure are reported. The closure can include dead paths and excludes address-taken callbacks/other programs reached by tail calls; it is not a dynamic profile.

| Program/function | Direct IR atomic sites | Direct-call closure sites | Retained P exclusive-load sites | Expected LSE relevance |
|---|---:|---:|---:|---|
| BCC sys_exit | 2 | 2 | 2 | seq_cst ADD family, including conditional latency path |
| BCC fentry_vfs_open | 0 | 1 | 1 | relaxed ADD in inc_stats; wrapper-only IR inspection would miss it |
| BCC handle_switch | 1 | 1 | 1 | seq_cst ADD |
| BCC sys_enter | 0 | 0 | 0 | No direct atomic benefit predicted |
| Tetragon generic_kprobe_process_filter | 0 | 1 | 4 | seq_cst OR in __update_mb_task; P can contain multiple copies after lowering |
| Tetragon generic_tracepoint_event | 0 | 0 | 0 | No direct atomic benefit predicted in this entry |
| Cilium cil_from_container | 0 | 0 | 0 | Relevant atomics are elsewhere in its module/targets, not this entry's direct closure |
| Katran ingress / OTel tracer / Tracee raw-exit and trace_sys_exit | 0 | 0 | 0 | No atomic-path gain predicted for these selected entries |

The Cilium bpf_lxc module retains seq_cst ADDs in __ct_lookup and __policy_account. Tetragon module-wide error/notification/other atomic sites are kept separately rather than called hot. Expected lowering is to the appropriate LSE add/or/and family while preserving ordering and result use; exact register/opcode selection and whether sites survive later LTO require the actual build. No memory-order weakening or outline-runtime helper is proposed. This evidence makes BCC exit/open/switch and the Tetragon filter the concrete C2 candidates. It does not explain Tracee's dominant raw-exit gap or promise a Katran/OTel improvement.

**Keep ARM native emission consistent:** the source locators identify the ARM branch of vendor/bpf/Makefile (shared app flags), kprog/arm64/trusted_specializer.py AARCH64_HELPER_FLAGS (helper/final native emission), and the ARM-only importC flags in kprog/x86/perf_context_lto.cpp. The latter already transfers target-cpu/target-features/tune-cpu from the entry and creates its target machine from those function attributes. A later implementation must carry the same+lse contract through producers and ARM load-time emission, preserving the existing reservedx26/inline-atomic ABI; changing only one helper compiler would not state a coherent policy. Its x86 branch/behavior must remain unchanged. `lse-policy-source-locators.tsv` records the read-only source hashes; no source or freeze-open row was changed in this pre-build step.

Next delivery under coordinator20:32Z is the ARM-only implementation and normal accepted-root/payload handoff, with current artifact provenance and verification receipts. That delivery is **not complete** here. Existing installed-code gaps remain explicit; there is no root, image, timing gain or verifier acceptance implied by this target proposal.

## C2 implementation scope: distinguish actual ARM routes (step 8)

The source-only follow-up narrows step7's list of flag locations. `lse-route-audit.tsv` records the current source hashes, observed HEAD and line anchors. No compiler/build/check/guest/image was run and no production source was edited.

There are two optimization boundaries which must not be conflated:

1. The loader-level call to native_context_lto_object in native_loader_trusted.cpp is inside an x86-only preprocessor block and names the x86 packaged compiler. Its existence alone does not prove that ARM goes through that block.
2. ARM nevertheless has common frozen-IR re-emission inside native-link. main.rs437-449 calls frozen_ir::specialize and selects `/opt/bpf-benchmark/native-bpf/arm64/kprog-perf-context-lto` from the ELF architecture. frozen_ir.rs reads the proof's embedded .llvmbc and invokes that compiler when frozen values, LPM facts or the XDP condition require it; otherwise it retains the existing P instruction path. This boundary, not the x86-only loader block, is the relevant ARM ISA-attribute transport route.

Both ARM cases consume the producer's target: direct rewriting retains the already compiled P instructions; the common frozen-IR path consumes the producer's embedded frontend attributes. perf_context_lto.cpp128-133 copies the selected entry's target-cpu, target-features, tune-cpu and frame-pointer attributes onto imported helper functions. Its final backend receives the resulting module/function attributes. Thus an all-app ARM producer+lse policy does not require an additional hard-coded ISA choice in that helper importer merely because its C frontend command currently lists the baseline tune. Actual new attributes, inlining and final instructions still need confirmation in the later build; this is source-path evidence, not a generated-object result.

The AARCH64_HELPER_FLAGS block in arm64/trusted_specializer.py belongs to compile_checked_simulator, which compiles the checked B representation into a different native leg. The current production-source reference search finds its definitions and internal uses but no caller from the current post service/loader flow. generate_post uses adapter.specialize on the supplied native input to generate B. Therefore step7's three locations were an audit list, **not a requirement to edit three active C2 paths**. Do not change the unused checked-native policy or any x86 branch just to make the list uniform. If that route becomes active again, its ISA contract needs a separate explicit review.

The minimal supported C2 source scope is the existing ARM arm64/aarch64 branch of vendor/bpf/Makefile's NATIVE_ARCH_CFLAGS, with the already proposed-march=armv8-a+lse. All six native producers inherit it, including Katran's separate warning/ABI variable. The shared x86 branch remains byte-for-byte unchanged. No new policy file, application knob, runtime feature argument or target override is needed for this proposal.

**Correction to an intermediate rebuild concern:** inspecting only the individual pattern-rule prerequisite lists initially suggested that a flag-only edit could retain old objects. The complete Makefile already has an explicit rule near518:

```make
$(KATRAN_NATIVE_OBJS) $(BCC_NATIVE_OBJS) $(CILIUM_NATIVE_OBJS) $(OTEL_NATIVE_UNIT_OBJS) $(TRACEE_NATIVE_OBJS): Makefile
```

Tetragon is also a phony rebuild recipe. This is not a newly discovered build bug: the Makefile hash is exactly the hash recorded in step7. Its existing dependency already makes the common flag edit rebuild native objects. **No additional Makefile dependency should be added.** No dry-run/build was used to reach that conclusion; it follows from the complete declared rule graph. Whether a future invocation actually rebuilds and stages every intended object remains a receipt to collect, not a result claimed here.

The native blob cache key includes the native ELF contents in native_loader_trusted.cpp2139. Rebuilding P with changed embedded target attributes therefore changes that input identity; the common IR path likewise consumes those updated bytes. No old cache was deleted or reset. This is source-defined cache invalidation, not evidence that a particular runtime cache was repopulated.

The coordinator20:32Z root/fix handoff remains the next delivery, while this direct user turn still forbids runtime/image/check work. This step supplies the narrower edit scope and transport explanation, with A57 incompatibility, installed-byte gaps and acceptance status unchanged. It does not claim an implemented flag change, an accepted root, or performance/verification improvement.


## C2 source implementation (step 9)

The coordinator20:32Z order explicitly authorizes ARM-only fixes and a common rule for all apps. The source now adds `-march=armv8-a+lse` to the existing arm64/aarch64 branch of `vendor/bpf/Makefile`'s NATIVE_ARCH_CFLAGS. This is the single producer edit justified by steps7/8. All six native app producers, including Katran, inherit it. The x86 branch and every other byte of this Makefile are unchanged; the optimization level, Neoverse-N1 tune, general-register restriction, inline atomics and reservedx26 remain as before. No helper-compiler knob, workload change or extra dependency was added.

The new freeze-open row names this file, quotes the operator's ARM authorization carried by the coordinator20:32Z order, and points to the retained Spark LSE boot receipt and the pre-build analysis. Its2026-12-02 date follows the existing ARM work window; it is not a build or acceptance receipt.

The source comparison is deliberately small: replacing this one ARM flag substring in the saved pre-edit Makefile reproduces the complete new file. The freeze file retains its previous bytes with one appended row. The existing all-native-object Makefile prerequisite and Tetragon phony recipe already cover rebuilding after this change, as corrected in step8. Neither rule was changed or executed. Before/after Makefile SHA-256: 0f630a987737d0df8f8392632d431b1dbcc83ae0a5c3ef096c2069979ea7431c / 7005187c76aaa2951b56dd530578a52b29bfcd976141f1b7904e1034e5113397.

The expected effect remains limited to surviving atomic paths: BCC exit/open/switch and the Tetragon filter identified in step7 can use LSE add/or/and lowering. This is a source-level expectation, not an observed instruction change, measured speedup or acceptance result. Selected Tracee/Katran/OTel entries have no predicted direct atomic benefit. The common product now explicitly targets an LSE-capable ARM machine and does not retain Cortex-A57 execution compatibility; the evidenced Spark host route is the intended target.

No compiler, build, workload check, image, guest, timing or Spark job was started for this step. No previously compiled object, runtime cache, payload list or accepted-root marker was changed. PERF's separately reported root196158 (source0942897f30, image53888c44fa73, loader4bedc5765e09; coordination20:53Z) predates this edit and must not be described as containing the new flag. That peer report supplies context, not an independently inspected root receipt for C2.

C2 source implementation is now present; delivery of an accepted ARM root containing rebuilt P and its updated embedded target attributes remains pending. The required later handoff is the actual new objects/root/payload identities and intended-route verification receipts. This turn's explicit no-run instruction prevents that dependent work. Existing installed-byte gaps and the other findings remain open; this flag change does not close them.


## Entry-save ownership and tail transfers (step 10)

C1's unreachable native mask reader is confirmed, but the fixed frame is also an explicit part of the current ARM tail ABI. This source pass makes that distinction concrete before treating the 40 B preservation subset as removable. `entry-preservation-evidence.tsv` pins 14 source blocks to full revisions, file/block hashes and line ranges; the corresponding blocks in the current checkout are identical. No native linker, compiler, check or guest was invoked. The reference ARM entry, loader mask transport and explicit current-design tail contract agree on the ownership below.

| State | Current owner and purpose | Consequence for a general correction |
|---|---|---|
| x19-x22 | Entry stripping reports only these four registers; the kernel native branch saves them regardless of that mask. P may retain its own saves when stripping declines a shrink-wrapped shape. | The four-bit mask describes delegated entry saves, not every register clobbered by every reachable function. |
| x23-x24, x27-x28 | P can preserve these in its own ordinary function frames; the wrapper also saves them in the fixed area. | Taken native tail calls discard P's frames without running their restores. The wrapper copies therefore cannot be called redundant merely because P has matching save/restore instructions. |
| x25 | The kernel maps BPF FP to x25. Native push forces fp_used, and the wrapper writes x25 to the BPF stack base even for the matched small VFS P, whose original code has no callee-save use. | A mask-only switch to find_used_callee_regs with mask 0 would omit a wrapper-induced clobber if the existing frame-base assignment remained. Coordinate preservation and removal of unnecessary setup. |
| x26, outer slot | prepare_bpf_tail_call_cnt saves the incoming x26 with the count slot, then sets x26 to that slot's address. The final epilogue restores the incoming value. | This save protects the kernel caller and owns the chain-wide count; it is distinct from the later five-pair save of x26. |
| x26, five-pair slot | The second save records the already established count pointer. A taken native tail call resets SP to x26 - 80 and reloads that pointer with the other pairs. | These are two different x26 values with different lifetimes. Counting the two saves as an identical duplicate would be wrong. |
| x29/LR and tail destination | The outer wrapper owns the caller frame record. Native tail lowering reconstructs x29 from x26 + 16, unwinds five pairs, then branches past the target's outer prologue to its save/entry region. | Entry frame size, tail unwind, target entry offset and final return must remain compatible across source and target programs. |

The retained run 11 prologues demonstrate why entry-only save reasoning is insufficient for larger code. Tracee trace_sys_exit at 0x8170 allocates 0xe0 bytes and preserves x29, x30/x28, x27/x25, x24/x23, x22/x21 and x20/x19. Tetragon generic_kprobe_process_filter at 0x8800 allocates 0x120 with the analogous larger-register saves. These are the previously hashed P disassemblies in static-P-metrics.tsv, not installed post-LTO code. The tail emitter's source comment explicitly permits a tail site at any function depth: a taken transfer leaves native frames behind. A callee's AAPCS promise to restore a register on ordinary return does not establish its restoration on that nonreturning path. These source facts do not show which tail paths executed in the timed programs.

Accordingly, **C1 remains a source cost/policy finding, not a confirmed current ABI violation or a simple missed-mask fix**. current-design.md's ARM row explicitly describes the reserved x26 and five-pair tail unwind; design.md's Boundary Rules require faithful handling of tail calls, exit and callee-saved registers. The observed source satisfies that fixed-layout description. The mask-consumption contrast with x86 and the small VFS overhead still motivate investigation, but do not override the stated ARM contract. findings.tsv now states this narrower classification.

A general change would need to account for wrapper-owned writes and the state abandoned by successful tails, including reachable local functions, while preserving stock/native target entry and final-return behavior. That requirement follows from the existing ABI; it is not a new workload gate or per-app policy. No kernel, linker or loader change is made in this step, and no quantified cost is assigned to these saves. C2 remains committed but unbuilt at f94376e8ed; no root or runtime acceptance is implied.

The C2 summary row is also brought forward to step9: the common Spark LSE source policy is implemented and unbuilt, rather than still awaiting ARM target authorization. Its runtime and A57-compatibility limits remain explicit.


## Return-transfer ownership across proof and kernel modes (step 11)

C4's two adjacent x0-to-x7 transfers come from different layers, and the linker word also serves a proof-object layout contract. `return-boundary-evidence.tsv` pins 12 source blocks, including the recorded run11 sources and current loader/generator routes. Each cited reference block is identical in the current checkout. This step reads source only; it does not invoke native-link, a compiler, simulator, verifier, guest or image tool.

The source-defined normal-return sequence is:

```text
P entry return -> linker return trampoline: MOV x7, x0
              -> kernel blob continuation: MOV x7, x0
              -> kernel epilogue restores -> MOV x0, x7 -> RET
```

The first two moves have the same source/destination and no intervening operation in the composed source. The epilogue's final x7-to-x0 move is a separate conversion back to the kernel caller ABI. Successful tail transfers bypass this normal-return continuation; local function returns still use the native return instruction. No execution frequency or timing cost follows from this source trace.

| Input/mode | Current entry-return handling | Boundary that must be preserved |
|---|---|---|
| Proof extraction without preserve-entry-abi, used by the loader entry-proof helper | Entry RET becomes a branch to the final MOV word. Local-function RET is retained. | The proof exports a named four-byte __native_link_arm64_ret_trampoline at blob_len-4. |
| Proof extraction with preserve-entry-abi, used by checked ARM specialization | The entry RET stays native. A final MOV and named four-byte symbol are still emitted, even when the ordinary entry return does not reach them. | Preserving this route is distinct from assuming that every proof entry already branches to the trampoline. |
| Kernel linking of a prepared proof | A preserved entry RET is redirected; an entry branch to the old named trampoline is recognized and redirected to the new trampoline. | Both proof forms converge on the kernel continuation. Conditional branches to the named trampoline are explicitly refused; local returns remain separate. |
| Frozen-IR re-emission | Generates another proof through the same native-link path and forwards preserve-entry-abi when requested. | Retain the two proof forms through re-emission, rather than treating only the original object path. |

This narrows C4's possible correction: **the existing kernel continuation can remain the owner of x0-to-x7 transfer**, while a future ARM kernel-mode linker can branch to that continuation without emitting its duplicate final MOV. Proof-mode layout must retain its four-byte symbol/word contract unless its consumers are deliberately changed together. A global deletion of append_u32(A64_MOV_X7_X0) would also alter proof metadata because arm64_proof_symbols locates its trampoline with checked_sub(4); it is not justified by observing duplicate moves in the installed composition. Removing the kernel transfer instead would assume every uploaded native body already supplies x7, changing the current kernel entry contract. The kernel is therefore the narrower existing owner to retain.

The candidate kernel-mode-only change would make a rewritten entry exit target the end of the blob, where bpf_native_jit emits the existing transfer before build_epilogue. That is a proposed placement contract, not an emitted/accepted artifact in this step. Its later implementation must preserve entry-exit branch placement, local RET behavior, both proof forms and the source-to-native boundary. No proof marker, linker, kernel, loader, cache or runtime payload was changed here. There is no claim that the timed run11 final blob was captured, that its jited length would shrink by exactly four bytes after all layout effects, or that this instruction explains a measured nanosecond gap.

C4 remains a redundant source instruction with a specific common ARM correction scope, not a safety bug. The design.md return-register rule and Boundary Rules require preserving the existing return mapping. C1's fixed frame and tail ABI are left intact. C2 remains committed but unbuilt at f94376e8ed; its accepted-root/payload handoff still needs later permitted build and verification work.


## C3 final-placement relocation contract (step 12)

The C3 follow-up traces an existing way to retain a bound call target until final executable placement. `call-placement-evidence.tsv` records 12 revision/file/block-hash source locators. The recorded ARM kernel and current kernel have the same cited call-placement block. No linker, compiler, kernel, check, guest or image was executed, and no production code changed.

The runtime wire already represents offset:u32, kind:u32, target:u64 in 16 little-endian bytes. Kernel kind 2 (ARM64_CALL) reserves 16 instruction bytes; kind 3 (ARM64_BL26) reserves 4. The loader's shared patch-size function accepts those sizes and its parser checks the extent against the blob. The actual stock trusted module kprog/stock-path/module/kprog_stock.c copies the bytes and relocation array into bpf_native_image, then arms it. This is the relevant source transport; the similarly named historical kinsn emitter is not used as evidence of the current stock module's behavior. Reading a header under kinsn only establishes the binding function that the current loader explicitly includes.

The ARM kernel computes displacement from the final executable RX body address plus relocation offset, rather than from the writable allocation. It requires four-byte alignment. A signed 26-bit word displacement covers -128 MiB through +128 MiB-4 bytes. Its two kinds differ outside that range:

| Relocation/path | Kernel writes | Producer obligation and consequence |
|---|---|---|
| Kind 2, in-range | One BL word at the slot start; the following 12 bytes are untouched. | The reserved trailing words must already be safe. On ordinary return, LR resumes at the second word, so a four-NOP placeholder gives BL followed by three NOPs. |
| Kind 2, out-of-range | All four words: materialize the fixed kernel address in x10, then BLRx10. | The target must have upper 16 bits 0xffff or the kernel returns ERANGE. Keep a full 16-byte slot and the original fixed target identity. |
| Kind 3, in-range | One BL word. | Requires only 4 bytes, but has no long-call space. |
| Kind 3, out-of-range | Returns ERANGE. | It is not a general substitute when final placement is unknown. |

The initialization detail matters: attaching kind 2 to an already emitted MOV/MOVK/BLR sequence would leave trailing operations after a near BL, because the kernel does not clear them. A future producer must initialize the whole reserved slot appropriately, rather than merely add a relocation to the existing sequence. **This is a prospective producer-contract hazard, not a claim that the present ARM path double-calls.** The current helper emitter materializes the target and BLRs directly, and the ARM RewriteResult returns no runtime call relocations. Existing map relocations appended by the loader are a separate mechanism.

A common ARM-only C3 candidate is therefore to retain the already resolved helper/map-operation target in an existing kind 2 relocation and emit a safe 16-byte call slot in kernel mode. It can reuse the current serializer, loader transport and kernel placement selector. Proof extraction must keep its current identified-call representation, and any lookup postprocessing and caller-clobber handling remain after the complete slot. No new kernel relocation number, framework setting, application selector or x86 change follows from this source audit. This is a source-compatible candidate scope, not tested end-to-end acceptance of changed call emission.

This route also limits performance claims. A near kind 2 call retains a 16-byte slot, and its return traverses the three remaining NOP words; it does not automatically remove 12 bytes or reduce the slot's dynamic instruction count to one. The current immediate materializer can already use fewer words for some addresses. Potential effects are direct-call prediction and removal of the address-materialization dependency, with actual placement, surviving call sites and performance still unknown. The 542 original-P relocation sites from step4 are not near-call counts or dynamic call frequencies. In particular the selected Tracee raw-exit wrapper and matched small VFS input have no ordinary helper call to which this change can be assigned.

C3 remains a bound-call codegen policy difference, not unresolved helper-ID dispatch or a semantic binding bug. Installed run11 calls/spans remain absent. This step leaves C4's proof/return contract and C1's fixed tail frame untouched; C2's committed common LSE flag is still unbuilt.


## C4 ARM source change and hot-entry scope (step 13)

The newest coordinator21:17Z order accepts C2's common LSE flag and names C1/C4 next, with the hot programs each changes. This step implements the narrowly scoped C4 source correction established in step11. In ARM rewrite_arm64_pass, the final MOV x7,x0 is now appended only in proof mode. Kernel-mode return patches still target ret_trampoline_word, which is the aligned blob end; the existing kernel continuation at that position performs the transfer. The ordinary kernel stream therefore omits one duplicate source instruction. No compiler, native-link, workload check, guest, image, timing or Spark job ran, and no output/root acceptance is claimed.

The proof branch still appends the same final word at the same point before all existing branch patching and symbol creation. Its four-byte named trampoline and blob_len-4 metadata contract remain intact. The kernel's existing normal return conversion, local native RET instructions, handling of old proof trampoline branches, return masks, frame preservation and tail lowering are untouched. The only Rust source difference is the guard and its explanatory comment inside the ARM-specific rewrite function; x86 emission and the kernel source are unchanged. The new freeze-open row quotes the ARM authorization20:32Z and cites the specific21:17Z C4 order and prior source evidence.

`return-change-hot-entries.tsv` lists all 11 previously selected hot entry symbols from six applications, with the retained P/object/disassembly hashes and their static RET addresses. All 11 have ordinary return sites: BCC sys_enter/sys_exit/fentry_vfs_open/handle_switch; Cilium cil_from_container; Katran balancer_ingress; OTel native_tracer_entry; Tracee raw-syscall exit/trace_sys_exit; and Tetragon generic_tracepoint_event/generic_kprobe_process_filter. handle_switch and native_tracer_entry each have two retained RET sites; the others have one. Multiple sites do not multiply the saving on one execution: an ordinary returning invocation reaches one exit, and a successful tail transfer bypasses the source entry's normal return. This is a common mode-based rule, with no app/program selector.

C4 consequently applies to ordinary exits even in the selected Tracee raw-exit wrapper, Katran and OTel entries for which C2 predicts no direct atomic-path effect. Its applicability does not depend on an ordinary helper call. The table does not show which exits survived frozen-IR re-emission, the frequency of taken tails or ordinary returns, or an installed instruction/time change. The actual new blob and installed code must supply those receipts later; no exact jited-size or nanosecond saving is inferred.

Source review confirms that replacing this guarded block by the prior unconditional append reproduces every byte of the original main.rs. Before/after file SHA-256: ba913c669b5eac974eab2c530ee1d3cc243f69886364607457af336c9e515671 / fdfc423bcc144045d3948775962827d6cf84d121f10b2c7139fd8f35bac26102. C1 remains the separately documented frame/tail ownership issue; this change does not shrink its fixed frame or replace its mask handling. C3's placement candidate is unchanged. C4 source is implemented but unbuilt. C2's source acceptance21:17Z and PERF-owned combined-root rebuild are separate from runtime/root acceptance; this lane started none of that dependent work under the direct user's no-run instruction.


## C1 tail scope, hot entries and existing B metadata (step 14)

The coordinator21:17Z order puts C1 next. This step supplies the hot-entry scope for a common tail-aware frame rule. `entry_tail_scope.py` reads the retained run11 ELF objects, follows defined CALL26/raw-BL local edges and records named bpf_tail_call sites, opaque indirect branches and direct exits from a function. It does not invoke native-link, a compiler, verifier or guest. Its two small tables retain object hashes, static sites and the entry-pair matcher's predicted mask. `entry-tail-metadata-sources.tsv` adds eight source blocks for B's marker and kernel metadata path.

Among the 11 selected entries, the direct-call closure has eight named tail sites in five entries: Cilium cil_from_container(3), OTel native_tracer_entry(2), Tracee raw-syscall exit(1), Tetragon generic_tracepoint_event(1), and generic_kprobe_process_filter(1). Their retained source shape needs full native-tail preservation unless later code removes those possible transfers. Six entries have no named tail in this census:

| Entry | Reachable P functions | Entry-pair matcher mask before final LTO |
|---|---:|---|
| BCC sys_enter | 1 | 0x1 |
| BCC sys_exit | 1 | 0xf |
| BCC fentry_vfs_open | 1 | 0x0 |
| BCC handle_switch | 1 | 0x3 |
| Katran balancer_ingress | 3 | 0xf |
| Tracee trace_sys_exit | 1 | 0xf |

The census finds no BLR, BR, unresolved direct call or out-of-function direct branch in these retained closures. It expands ordinary defined calls, not helper callbacks or other programs reached through a tail. Normal producer flags already disable sibling-call optimization. Absence of a named tail here is **a candidate, not final linked-P eligibility**: frozen-IR re-emission can change code, and the proof's preserve-entry-abi choice can change which saves are delegated. The mask describes the current source matcher's pair rule, not a captured load-time ABI file. Positive tail sites are not dynamic tail counts either.

The existing B path is concrete. companion.has_tail_call is set from source helper-call records. Direct native loading uses that flag (plus the x86 tail-count relocation case) to choose whether synthesized B contains a tail marker. The verifier structurally recognizes BPF_FUNC_tail_call and propagates tail_call_reachable through B subprogram calls to prog->aux. A kernel field therefore exists that could select frame shape, but **it describes submitted B and is not by itself evidence that final linked P lacks a transfer**. Current ARM native-link output has no corresponding runtime tail relocation fact for this choice. A two-instruction stub or clear B flag must not be equated with a native no-tail property.

The coherent C1 candidate is narrower: preserve the full layout for possible outgoing native tails and exception boundaries/callbacks; use the delegated entry mask only when actual P and B's frame description agree that no native tail can abandon P's own restores. In that ordinary path, forced BPF-FP setup must also be absent or its x25 clobber separately preserved. Keep the outer FP/LR and x26 count-pointer prefix and PROLOGUE_OFFSET unchanged. A full-frame source can then restore its own fixed frame and enter a smaller-frame target at the same tail-entry point; the target owns its saves. An incoming tail alone does not require an outgoing-tail frame. This is source-level ABI reasoning, not a tested mixed-frame result.

That rule uses code properties for every app, with the six entries above as source candidates. VFS open is the clearest small case: matched P has no own callee-save use, helper/local call or delegated entry mask. It does not justify deleting five saves for the five tail-bearing entries, assigning a nanosecond cost, or treating the whole 40 B source subset as already removable in a deployed root. No kernel/linker/loader edit is made. The existing kernel pre-commit hook was read: it permits only deletions apart from verifier-limit defines; a parent ARM freeze-open row does not change that submodule hook. No hook change or bypass was attempted.

C4 source 9cd68c247e is delivered but unbuilt by this lane; C2 source f94376e8ed is coordinator-accepted and its combined-root rebuild is PERF-owned. C1's remaining implementation work is actual-P/marker agreement and coordinated frame selection under the current repository rules. This turn honors the direct no-run instruction and supplies no build, root, installed bytes or performance/verification result.


## C1 conservative opt-in transport and first source class (step 15)

This follow-up makes the smaller-frame proposal compatible with existing producers without trusting absence of B's tail marker. **Ordinary-frame use should be an explicit producer-derived opt-in; an unmarked native image keeps the current full frame.** A zero delegated-register mask alone is not the opt-in. The final ARM producer would set it only for a closed emitted-code class whose normal returns cannot abandon native saves through a tail. Exception-boundary/callback behavior and any remaining wrapper-owned register writes still require their existing preservation.

The first source class can be deliberately narrow and common to every app: a closed call-free entry, no tail/opaque control transfer, and ordinary identified returns. The extended ELF reader now counts every direct call site, including local/self calls, so a one-function closure containing recursion is not mistaken for call-free code. Of the 11 retained entries, only BCC fentry_vfs_open is a call-free source candidate. Its loop, return and mask 0 are already tied to the matched VFS input. Other retained entries contain direct calls: BCC sys_enter 4/sys_exit 8/handle_switch 10, Katran closure 87, Tracee trace_sys_exit 56; the five tail-bearing entries also remain outside this initial class. Final frozen-IR emission must establish the class again; the table is not an installed-code certificate or evidence of a deployed frame change. The general rule can apply wherever the same code property occurs, without an application selector.

There is room in the existing transport, but current acceptance is intentionally narrower than its width. `entry-tail-metadata-sources.tsv` adds 12 source records (20 total) for the following boundaries:

| Boundary | Current source contract | Proposed C1 handling |
|---|---|---|
| Embedded .native_link_abi | Version 2, four-bit mask parsed as u8 by native-link. | Keep it unchanged; it describes delegated entry saves for the proof. |
| Final runtime .abi.tsv | Kernel-mode output currently formats the same four-bit mask after proof-mode output has returned. | Compose an ARM-only runtime word from the low save bits plus a separately defined ordinary-frame opt-in derived from final P. |
| ARM loader parser | Returns u32 but currently rejects every mask above 0xf. Both cold and cache-hit paths call it. | Accept only the low save bits and the one documented ARM opt-in; reject unknown bits. Preserve x86's four-bit domain and existing output. |
| Upload/module/kernel image | linked.callee_saved_mask -> __u32 chunk.reserved -> image->callee_saved_mask(u32), copied without narrowing. | Carry the runtime word through these existing fields; no new chunk layout or relocation kind is needed. This still extends the ARM field's semantics. |
| Kernel entry/return | Every native image currently takes the full five-pair branches. | Require the explicit ordinary opt-in before a smaller-frame path, retain full behavior for unmarked/required-full cases, and use the low save bits for ordinary preservation. Keep entry/return predicates consistent. |

The producer must not put the opt-in into the embedded proof mask: read_proof_abi's u8/four-bit check would reject it. Conversely, simply widening the loader's numeric range would not derive a trustworthy frame fact. The actual emission analysis, final sidecar composition and both loader read paths must agree. No exact flag number, production parser, format version or kernel condition is changed in this analysis step.

This proposal keeps the existing full frame as the compatibility default. In source terms, an old producer remains unmarked for a new kernel; a current old kernel still takes its unconditional full native branch even if a newer ARM loader transports the opt-in. An old loader rejects a flagged numeric mask with its existing four-bit error. These are deductions from the cited source, not executed compatibility results. They avoid treating legacy mask 0 blobs as automatically safe for frame removal.

No change to B's marker is needed just to request the ordinary frame: this explicit native-side fact can be an additional prerequisite, while B's existing tail/exception requirements remain conservative. The outer FP/LR/x26 prefix and tail-entry offset must stay fixed, and the ordinary path must remove or preserve the forced x25 setup coherently. Successful outgoing native tails keep the full unwind contract. Retaining the initial call-free class also avoids assuming that a normal-returning native callee or helper callback cannot leave state behind through a transfer.

The current cache already keys on native ELF contents and linker file identity. Both freshly linked and cached ABI files are parsed into the uploaded word. Unmarked old cache contents would retain full-frame behavior under the proposed convention; no cache flush was performed or is inferred to be necessary. This does not establish that any running cache has adopted the proposal.

C1 now has a concrete opt-in/legacy behavior and a first hot source candidate, but no production implementation. The current kernel deletion-only hook remains unchanged; the proposed kernel additions have not been attempted or admitted through it. C4's delivered source and PERF's existing combined-root queue are unaffected. No compiler, native-link, workload check, build, image, guest, timing or Spark job was started in this step.


## C1 entry-pair addressing audit (step 16)

Before extending the entry ABI, this pass examines whether the existing pair matcher can remove an SP update together with a save. The source's arm64_stp_ldp_pair_regs checks the 64-bit pair encoding, SP base and registers; it does not distinguish offset, pre-index and post-index addressing. plan_arm64_entry_abi_strip later accepts a register with one save and one or more restores, including multiple exits. Removing a pre/post-index instruction also removes its SP delta. That observation alone does not establish a bug: the discarded allocation can be exclusively for the discarded save slots.

The retained six manifests contain 349 rows, including 49 without an explicit full symbol. Those 49 remain unresolved for this audit; no truncated program name is guessed into an identity. Selector duplicates among the explicit rows are deduplicated by object/full symbol. All 286 resulting entries were found in their retained objects; none had a missing object or symbol. `entry-pair-catalog.tsv` records per-app counts and manifest hashes. The common ELF reader now writes this catalog audit and `entry-pair-writeback-sites.tsv` without linking or executing any P.

The eleven selected hot entries have no accepted writeback pair: their matched save/restore pairs use offset addressing, or the entry has no pair (VFS open). The wider explicit catalog has one accepted writeback entry, Tetragon bpf_multi_usdt_v61.native.o:filter_file_buf. It yields mask 0x1 and these three sites:

| Object PC | Instruction | SP delta |
|---|---|---:|
| 0x2400 | stp x30,x19,[sp,#-16]! | -16 |
| 0x2424 | ldp x30,x19,[sp],#16 | +16 |
| 0x251c | ldp x30,x19,[sp],#16 | +16 |

The saved disassembly has exactly these three SP/wsp references and no other SP use in the function body. It has two return paths and ordinary local calls. Thus this observed frame is storage for the removed entry pair; the proposed local-data/stack-argument corruption is **not demonstrated by this case**. The wrapper's delegated x19 preservation and rewritten entry returns remain relevant. This pass does not certify callees or installed code, and it does not infer dynamic execution of this catalog entry.

The retained listing is `/var/tmp/kprog-tmp/armperf/tetragon-filter_file_buf-pairs.dis`, SHA-256 32c435e36c96458c40c37153e85866ac172e5326f3abc757b71c05fb27ce0cc8. The site table pins the object and function-body hashes. These are read-only disassembly/ELF observations, not a linker test or a synthetic counterexample. No new defect ID or production fix is asserted from a possible encoding hazard alone.

This narrows the C1 implementation requirement: a frame transformation must account for SP effects and remaining stack users, not just matching register numbers or a call-free label. Conversely, rejecting every writeback pair as inherently wrong would discard a storage-only case without establishing a semantic failure. The initial ordinary-frame source seed remains the matched call-free VFS entry, which has no callee-save pair. Existing source evidence still does not close actual emitted-code, frame-mode admission or runtime acceptance. No kernel/linker/loader change, compiler, workload check, image, guest, timing or Spark job occurred.


## C1 trim P entry saves under the existing full kernel frame (step 17)

There is a narrower C1 source change that does not require a smaller kernel frame or the proposed opt-in transport. The canonical ARM native wrapper already saves/restores x19-x28, but P can still contain its own higher-register entry saves. This step adds an ARM **kernel-mode-only** plan for conservative duplicate P saves. It retains the kernel's full frame, reserved x26/tail layout, existing proof code, low four-bit masks, LR pairs and x86 behavior. No kernel edit, new mode flag, ABI field or format change is involved. The earlier ordinary-frame opt-in remains a separate future option for kernel-wrapper cost, not a prerequisite for this change.

The implementation recognizes a prologue prefix of fixed SP allocation and callee-save stores, with existing proof NOPs allowed. It selects only pure x23-x28 offset-addressed pairs, never an LR pair or writeback allocation. It requires one paired save per touched higher register, matching pair/register/slot reloads, and a terminal restore suffix leading to a native return or the already recognized proof return trampoline. Additional higher-register pair accesses, a frame-pointer prologue, unmatched restores or other suffix work leave the existing entry intact. Local-function saves are outside this entry-only plan. The new routine returns extra NOP positions through the existing rewrite mechanism and propagates symbol-reading errors normally.

`entry-extra-save-scope.tsv` records the retained pre-build scope with object and function hashes. The first pair-only inspection suggested four entries, but the full pair-use scan is stricter: **only selected Cilium cil_from_container matches**. Its two prologue stores at relative 0xc (x27/x25,SP+112) and 0x10 (x24/x23,SP+128), and matching reloads at 0x4b0/0x4ac, are the four source candidate words. The x30/x28 pair at 0x8 and its restore remain intact. Katran, OTel, Tracee trace_sys_exit and both Tetragon entries have additional higher-register pair accesses; the plan keeps them. For example Tracee stores x23/x27 at SP+8 and the Tetragon kprobe stores x27/x27 at SP+96 as body data. Treating every matching register pair as an ABI save would remove real work. The BCC entries and Tracee raw-exit wrapper have no extra pure-higher prologue pair in this audit.

For a normal return through the selected Cilium shape, two STPs and two LDPs would become four NOPs. A successful outgoing tail already bypasses P's own restore suffix; this plan would only avoid the two prologue stores on such a path, while the unchanged kernel tail frame still restores the caller state. These are source execution-path statements, not measured frequencies. NOP substitution preserves word positions and blob layout; it does not remove 16 bytes or reduce instruction count. No nanosecond gain is claimed, and the actual re-emitted proof/kernel blob may have a different eligible shape.

Proof mode never calls the extra planner, so its higher save slots and embedded ABI remain as before. Kernel mode still uses the existing final proof after frozen-IR processing and preserves the four-bit metadata. This optimization relies on the current canonical full native frame: a future smaller-frame implementation must coordinate higher-register ownership instead of combining the two blindly. The explicit caller/frame ownership is the same reason existing local-call and tail lowering remain untouched.

Source review found this bounded route preferable to adding the earlier producer/parser/kernel frame-mode protocol merely to address duplicate P spills. It adds one private planner and one ARM entry call site (83 Rust lines net); the prefix, count and terminal-suffix guards keep body spills/LR/writeback effects out. The remaining source diff is the ARM freeze-open record and lane evidence, with no tests/configuration/dependency additions. main.rs SHA-256 before fdfc423bcc144045d3948775962827d6cf84d121f10b2c7139fd8f35bac26102 / after 338433976030aad0f86c0e20d9c88dadab8661bdfbc1fb13cbfb741ce03b24c8. Reverse removal of the planner/call restores the baseline source; no broader code was rewritten.

This is **implemented source, unbuilt and unverified by native-link/compiler/workload execution**. Only retained-object/disassembly analysis and source review were performed. No kernel hook was changed or bypassed, no root/payload was rebuilt, and no timing, workload check, guest, image or Spark job was started. The freeze row cites coordinator20:32Z/operator ARM authorization and coordinator21:17Z C1 priority. C4's previously delivered source remains in place. PERF owns the combined-root work; later actual blob/installed-code receipts must establish uptake and behavior before any acceptance or speedup claim. PERF23:03Z separately reports combined rootf030f838bc6f/export3e0e25ec633f ready for check5/run14, with C1/C4 explicitly unadopted; this peer report is not C1/C4 root acceptance or an independently inspected image in this step.


## Refresh C1/C4 scope against the published LSE producer (step 18)

This step joins the run11 scope to PERF's published combined-root receipt at commit 016104dc8a, then reads the hash-matching newer P files from vendor/build/native-bpf/arm64/stage. It does not inspect or launch an image, guest, process, compiler or native-link. `lse-entry-refresh.tsv` pins the receipt commit/hash, producer result hash, before/after object and function hashes, saved-disassembly hashes and the resulting entry predictions. Each sampled before-object hash matches the earlier retained run11 metric; each newer object and saved listing matches the published after receipt. The reader parses the same object byte buffer that it hashes, so object identity and parsed text are one snapshot.

The producer receipt reports build/final 0 and the all-six-app LSE stage later packaged by PERF. Across the selected 11 functions, four bodies changed and seven are byte-identical. The four changed bodies have the following reported static instruction and atomic counts:

| Function | Before -> after instructions | New atomic sites |
|---|---:|---|
| BCC sys_exit | 187 -> 183 | 2 LDADDAL |
| BCC fentry_vfs_open | 9 -> 7 | 1 LDADD |
| BCC handle_switch | 271 -> 269 | 1 LDADDAL |
| Tetragon generic_kprobe_process_filter | 2265 -> 2257 | 4 LDSETAL |

These are producer code observations, not retired-instruction counts or time measurements. Existing ordering/result-use evidence remains in the earlier hot-IR analysis and the producer receipt. The payload also records embedded +lse/+reserve-x26/-outline-atomics attributes; this turn reads that reported attribute evidence and does not run IR generation/disassembly. The two additional Cilium helper-name rows in PERF's thirteen-row sampling have no standalone disassembled function, so they are not new evidence of executed atomic work.

C1's selected Cilium cil_from_container body is byte-identical across the old and rebuilt P. Its strict extra-save analysis still predicts the four sites 0xc/0x10/0x4ac/0x4b0, and all other selected entries remain outside that plan. The main source change aa078ade1d is still unbuilt by this lane; analyzing the newer input cannot establish how its proof/frozen-IR/kernel outputs will look. This refresh removes the need to extrapolate that input shape solely from run11 while preserving the post-LTO/installed-byte boundary.

C4's input scope needs one update: rebuilt BCC sys_exit contains two RET sites instead of one. The selected 11 newer P functions therefore have 14 RET sites, compared with 13 in the old scope table. A returning invocation still takes one exit, and successful tails bypass the source entry's normal return. C4's proof-preserving kernel-mode return rule handles entry exits as a class; the increased static site count is not a multiplied per-call saving. This is P input analysis, not observed C4 output.

The pinned payload reports image f030f838bc6f/export3e0e25ec633f and saved-artifact acceptance with C1/C4 explicitly excluded. This lane hashed producer inputs and read the immutable receipt; it did not revalidate OCI/root contents or claim current B/guest/timing acceptance. No payload list, image, native stage file or production source changed. C1/C4 still need a permitted actual linker build and output/root/verification handoff. No timing, workload check, guest, image or Spark job ran.


The newest coordinator23:17Z accepts f030 as the C2/guard/generation base and asks for C1 source review and a per-fix instruction list before PERF's component rebuild. `fix-instruction-scope.tsv` supplies that list on the newer P inputs: C2's four sampled atomic changes, C1's four exact Cilium words/relative and object PCs, and C4's kernel-mode final MOV omission for ordinary entry returns. The rows also show overlaps: C2+C4 for the four atomic-changing functions, C1+C4 for selected Cilium, C4-only among the remaining selected functions. These labels describe these samples, not every program in each app or isolated causal speedups in run14.

Read-only C1 source review confirms the call is inside ARM rewrite and gated by is_entry&&!proof_mode; the existing low-mask matcher is unchanged. The added planner keeps LR pairs, writeback allocations, frame-pointer prologues and nonterminal/body-work suffixes. In the saved new Cilium listing, the two candidate save slots SP+112..143 have only their matching prologue/epilogue direct SP references; other direct SP memory accesses lie below those slots or in separate save slots, and the shown address calculations into local objects start below them. This direct-use observation does not prove arbitrary indirect aliases or replace output-level verification. The existing canonical full native frame remains the higher-register owner. The new plan writes NOPs through the existing code-position map, and load-site decoding occurs on the resulting blob.

The source-inspection and instruction-listing work is complete for this handoff. The direct user instruction still forbids executable checks: no Rust compile, native-link invocation, unit/functional/verifier check, image work or runtime validation was performed. C1/C4 are source-reviewed inputs for PERF's authorized component-build queue, not compiled or runtime-accepted artifacts. That distinction remains explicit despite the coordinator's requested delivery window.


## C1 scope beyond the hot sample (step 19)

The 11-entry instruction matrix is a hot sample, not an app-wide bound on the C1 rule. `lse-entry-extra-catalog.tsv` now covers every explicit object/symbol identity in the six rebuilt producer manifests. The reader hashes each manifest and every parsed object against the immutable 016104dc8a payload; it hashes and parses each object from one byte snapshot. Manifest rows with only truncated program names remain unresolved rather than being guessed into symbols. `lse-entry-extra-candidates.tsv` pins each positive entry's object/function/manifest hashes, function address, candidate store/restore offsets and hot-sample membership.

| App | Explicit entry identities | Program-only rows unresolved | C1 candidate identities | Candidate NOP words |
|---|---:|---:|---:|---:|
| bcc | 26 | 3 | 0 | 0 |
| cilium | 61 | 10 | 3 | 11 |
| katran | 3 | 0 | 0 | 0 |
| otelcol-ebpf-profiler | 24 | 2 | 8 | 30 |
| tetragon | 76 | 17 | 7 | 22 |
| tracee | 96 | 17 | 2 | 4 |

The six manifests have 349 rows: 49 omit explicit symbols, and deduplication of object/symbol selectors yields 286 matched entry identities with none missing. Twenty identities have candidate extra pairs, totaling 67 candidate word positions when summed by identity. Only selected Cilium cil_from_container belongs to the earlier hot sample; its four offsets remain unchanged. BCC and Katran have no positive entry in this explicit-symbol census. These statements do not classify the 49 unresolved rows or actual live loading.

The wider candidate set includes Cilium tail_icmp6_handle_ns and tail_no_service_ipv4; eight OTel unwind entry identities; seven Tetragon filter-argument/cgroup entry identities; and Tracee send_bin/send_bin_tp. Multiple epilogues can give one store and two reload candidates (three static NOP words), but an invocation does not execute both mutually exclusive returns. The table counts object/symbol identities; all 20 positives have distinct object/address keys in these inputs, although different objects can contain identical function bytes. Neither 20 entries nor 67 word positions is an execution-weighted saving.

This extends the source handoff to PERF: C1 can affect entries outside the selected run11 hot list after the actual proof/frozen-IR path. A kernel-mode build must determine its own emitted eligibility; these original-P predictions are not a promise that all 20 survive rewriting, a proof of indirect stack-slot ownership, or evidence of compiled/runtime acceptance. The earlier direct-slot inspection applied only to selected Cilium and is not generalized to these additional entries. The Python reader's terminal classifier covers native RET shapes; the Rust planner also understands a recognized proof return-trampoline branch. No production compiler/linker or P code was executed in this step.

PERF's bcf1eacf39 component-refresh commit is procedure evidence: it adds the cross-built native-link copies to the existing refresh path and records their source identity. It does not by itself deliver a new accepted C1/C4 root, prove a four-word output change, or supply runtime results. The accepted f030 base remains the C2/guard/generation cut until a later published artifact receipt says otherwise. Existing 11-entry fix-instruction-scope.tsv and all prior analysis tables are byte-identical after this extension. No build, workload check, guest, image, timing or Spark job was started or collected by this lane.


## Direct stack-slot uses in C1 candidate inputs (step 20)

`entry_slot_uses.py` inventories the 20 positive original-P entries from step19 using static aarch64-linux-gnu-objdump listings. It verifies each object's and function's pinned hashes, compares every disassembled word against the hashed function bytes, requires complete instruction coverage, and retains the full listings in /var/tmp/kprog-tmp/armperf/. It neither links nor executes P. `lse-entry-slot-uses.tsv` is the compact per-entry result: candidate save intervals, direct-memory counts, SP assignments, distinct SP-derived address offsets, unresolved uses and disassembly hashes. The full 7,783 SP-reference rows (1,890,023 bytes) remain in scratch as step20-slot-references.tsv, with path/hash recorded in the compact table.

Across these 20 inputs, there are 5,756 direct SP-memory sites and 1,984 instructions that form SP-derived addresses. Excluding the proposed save/reload instructions themselves, **no classified direct SP-memory access overlaps the candidate save intervals**. No SP reference remains unclassified in these listings. Each function has one initial fixed SP subtraction and one or two matching SP additions at its listed return suffixes (20 subtractions and 23 additions in total); candidate pairs use offset addressing. Every recorded SP-derived starting offset is below the first candidate save interval. These counts include static instructions on multiple paths and are not execution counts.

For example, selected Cilium still has candidate intervals [112,128) and [128,144), while its recorded address-forming offsets range from8 to88. Tetragon cgroup entries have candidate interval [48,64), with address starts as high as44. A starting address below a save interval does not establish the size or bounds of later memory operations. The reader does not follow derived-pointer arithmetic, value aliases, callees, control-flow feasibility, or load-time proof/frozen-IR transformations. It therefore supplies a direct-use inventory, not an indirect-alias or stack-ownership proof. The canonical full kernel frame remains the premise of C1.

This pass finds no additional direct-overlap defect in the retained candidate shapes and does not add a production change, acceptance gate or test. It extends the earlier selected-Cilium direct-slot observation to the explicit candidate roster without claiming all slots are semantically private. C1/C4 built-output identity and behavior remain later receipt questions. No compiler, native-link, unit/functional/verifier check, build, guest, image, timing or Spark job was started or collected by this lane; only offline disassembly/data analysis and required Git publication hooks were used.


## Bind the packaged linker to the runtime generation path (step 21)

PERF's published f07e66a717 receipt advances C1/C4 from source-only to a reported cross-built and packaged ARM executable. `linker_uptake.py` joins that immutable payload to linker-root-collected.json and the prior 016104dc8a payload, then reads only committed source. `linker-uptake-sources.tsv` records the receipt/source hashes, line ranges and limits. All eight recorded linker source hashes match commit3f24789282; main.rs is byte-identical to reviewed C1 commit aa078ade1d (SHA338433976030aad0f86c0e20d9c88dadab8661bdfbc1fb13cbfb741ce03b24c8), which includes C4. The published collector and payload linker records agree, and the two published producer maps remain identical for all119P files. No image, root filesystem, executable or archive was opened by this analysis.

The receipt reports ARM native-link SHAfd73c3c4c00195d031457993634183684fbc36463e4e8389459d21dc0918cdd5, 2,759,728 bytes, build/CLI-help status0, in both /usr/local/bin/native-link and the checkout's ARM release path. Those are the only changed image records relative to f030; loader4bedc576, service source5e6c72, kernel0977c4b2 and the LSE P identities remain as reported before. The reported new image is e91d57c92f0bdc9c3e1d8aa4fd44d32aacc36eb2d47495df01470449db953501, regular export714857472B/SHA4fc67553779966e37a0f29707b831781d0cc1bbdfb62170195a91f08c8e5247a. These are PERF's saved-artifact results; this lane did not independently inspect an image or run the executable. The executable's1,584-byte size difference is not a per-program C4 size saving.

The committed service path at5e6c72 creates a new TemporaryDirectory per request and writes source-identities.json with the SHA-256 of args.native_link. It passes that same argument to ARM specialization and the loader. ARM specialization first calls --mode proof --preserve-entry-abi. That proof step does not enable C1's kernel-only extra planner, and C4 retains its named proof return word there. The trusted loader later copies the prepared proof and invokes the selected tool with --mode kernel plus the link plan: this is where C1/C4 must take effect. Original-P offsets and a successful proof/CLI invocation alone cannot establish those final changes.

The loader resolves an explicit path first, then BPFREJIT_NATIVE_LINK_BINARY, then /usr/local/bin/native-link. Both the entry-proof cache and kernel-template cache include linker identity through the shared helper: path, file size and mtime, rather than SHA-256. This refresh changes reported size from2,761,312 to2,759,728, so its cache-key input changes even if an old timestamp were preserved. A trusted request's kernel cache is additionally scoped below its prepared proof's request directory. The examined source therefore gives no reason to prescribe a blanket cache flush for this cut. This is source evidence about key material, not an observed cache miss; it does not establish general content-identity protection for a same-size/same-mtime replacement. The future request's source-identities.json can identify the selected tool even when defaults or overrides differ.

The remaining analysis boundary is specific: the request's actual native/proof objects, tool identity/command, link plan and final kernel blob are needed to count changed save/return words. No generated program output or verifier/runtime/timing verdict is present in the packaging receipt. The20-entry/67-word census and selected four Cilium words remain predictions. No new collection or run is requested here. Also, the two-copy packaging delta f030->e91 is not a measured isolated C1/C4 comparison: proposed timing run14 against old run13 also crosses C2/generation/guard changes. Future per-program timing differences cannot by themselves separate those causes.

findings.tsv now records the newer compiled/packaged receipt for C1/C4, keeping output/runtime acceptance pending. Earlier step sections describe their state when written. This step changes records/analysis only, preserves source and peer queues, and runs no compiler, native-link, cache replay, unit/functional/verifier check, build, guest, image, timing or Spark job. Normal required Git publication hooks remain in use.


## Candidate counters and tail-chain attribution (step 22)

The20-entry C1 input roster is now associated with retained ARM run11 native-phase counter rows in `c1-candidate-counter-scope.tsv`. `candidate_counters.py` reads the counter ledger, app totals and candidate roster from immutable commit39429c2289, and verifies each producer manifest against016104dc8a. It uses each explicit manifest program selector rather than truncating full function names. Where a candidate declares prog_type, that constraint must also match. Map-prefix/helper predicates are retained in the table but cannot be resolved from these counters; associations are not proof of the chosen native object or emitted C1 eligibility. The earlier counter ledger and run results are unchanged.

| Retained counter association | Candidate identities |
|---|---:|
| Positive compatible selector counters | 1 |
| Compatible selector counters are zero | 7 |
| No same-name native-phase row | 11 |
| Same-name rows exist, explicit program type differs | 1 |

The positive association is Cilium cil_from_container: IDs279/337, sched_cls, original tag5aab4cb104333426,207897062+215214188=423111250 counter calls. These are100% of Cilium's included native calls under the existing>=100 filter. This is the distribution of retained caller counters, not a count of future C1-modified instructions or a decomposition of the caller's duration. The bpf_xdp tail_no_service_ipv4 candidate explicitly requires type6/XDP; four same-name zero-counter TC/sched_cls rows are therefore rejected rather than assigned to that candidate. Its manifest also has multiple object/map-prefix variants, so name alone would be insufficient even without the type mismatch.

The seven zero-counter compatible associations are OTel perf_unwind_perl/php/ruby/stop, Tetragon generic_rawtp_filter_arg, and Tracee send_bin/send_bin_tp. **Zero does not establish that these functions did not execute.** `counter-scope-sources.tsv` pins the existing evaluation.md5.6 caveat and the kernel's actual accounting wrapper: __bpf_prog_run times the entire dispatched function and updates that program's counter after it returns. The ARM native tail template instead jumps to the target bpf_func plus tail-entry offset without entering another outer accounting wrapper. A target can execute with no increment to its own counter, and its work can remain inside the outer caller's duration. The source records do not establish which targets or how often they ran in this workload.

Accordingly, neither zero nor missing target rows bounds C1's dynamic benefit, and neither the one positive association nor the earlier11-entry hot sample establishes that only Cilium can show a C1 effect. In particular an OTel unwinder change could appear in native_tracer_entry's measured duration if that chain is taken. Conversely, the twenty input candidates do not prove twenty active or transformed entries. No tail edge/frequency is invented, no caller-to-target timing partition is computed, and counters are not filtered or corrected to manufacture one. Actual run14 tool/output identities and the workload's real paths remain separate evidence.

This step adds only offline records and an analysis reader. It changes no production code, benchmark settings or raw counters and requests no new capture, instrumentation, check or run. No compiler, native-link, cache replay, verifier/workload check, process collection, guest, image, timing or Spark job was launched. Required normal Git publication hooks remain in use.


## LSE register effects across linking and simulator generation (step 23)

The C2 rebuild introduces machine instructions that also pass through map-fact analysis and simulator generation. `lse_effects.py` relates the eight sampled new atomic words to the packaged source rules without invoking native-link, the generator or the simulator. `lse-register-effects.tsv` pins each object's/function's hash, saved-listing hash, exact word and register fields. `lse-effects-sources.tsv` pins seven relevant source blocks to the f07e66a717 receipt: linker3f24789282 and service5e6c72. The retained sampled disassembly inventory and actual producer bytes agree; all eight words match the explicit LSE RMW encoding class.

All eight return their observed value through Rt=x8/w8. Five alias Rt with input Rs (one BCC sys_exit LDADDAL and four Tetragon LDSETAL sites); three alias Rt with address Rn (the other BCC sys_exit site, VFS-open LDADD and handle_switch's32-bit LDADDAL). This makes operand order relevant: the destination's old register value can still be needed as the arithmetic operand or memory address. These are static register relationships, not an assertion that a map identity is present at any such instruction.

The packaged a64_written_regs source explicitly classifies LSE RMW as writing Rt. Both the fixed-point map-fact analysis and linear emitter invalidate those written registers; the load-destination metadata classifier also explicitly identifies LSE's Rt. Thus the examined source rules predict clearing x8's prior identity at each sampled site, including when x8 previously held the address. This pass finds no missing LSE destination-invalidation case in these eight words. It does not execute the decoder or establish actual final load-site records, and it does not close the separate historical branch-join/installed-plan gap.

The bundled generator recognizes LDADD/LDADDAL/LDSETAL and encodes destination=operand2, input=operand1, base=memory operand, with width from the register spelling. Its plain LDADD gives ordering AUX0; the sampled AL forms give AUX3. The simulator source dispatches these to fetch_add/fetch_or, resolves the address and input into temporaries before the atomic operation, and writes the old value to the destination at the macro's end. The32-bit path writes a32-bit register result. Source order therefore accommodates the sampled input/result and address/result aliases. These observations do not prove generated B, fault-recovery/tag paths, memory-model refinement, stock-verifier acceptance or runtime behavior.

No CAS/CASP/SWP, byte/halfword or XZR store alias occurs in this eight-site sample, so this is not a certificate for all LSE encodings. No new defect, production fix, test or acceptance gate is introduced. The pass adds source/input evidence for the delivered common flag change and leaves actual prepared-proof/kernel output and runtime interpretation pending. No compiler, native-link, generator/simulator execution, check, cache replay, process collection, guest, image, timing or Spark job ran; required normal Git hooks remain in use.


## Separate native means from speedup denominators (step 24)

The original arm64-versus-x86 question has two different quantities: measured native ns per counted dispatch, and the within-ISA eBPF/native speedup. `app_comparison.py` recomputes both directly from the immutable b8efddcb56 counter ledger's included raw time/count sums, without using rounded app means. `app-cross-isa-factors.tsv` retains those sums, included-instance counts, input commit/hash and factors for all six apps. The existing>=100 per-phase inclusion definition is unchanged.

Let E be the eBPF phase mean and N the native phase mean. The accounting identity is `(E_ARM/N_ARM)/(E_x86/N_x86) = (E_ARM/E_x86)/(N_ARM/N_x86)`. It separates the baseline comparison from the native comparison; it is not a causal decomposition or an equal-work normalization.

| App | eBPF mean ARM/x86 | Native mean ARM/x86 | Speedup ARM/x86 |
|---|---:|---:|---:|
| OTel | 0.092242 | 0.094053 | 0.980746 |
| BCC | 0.815859 | 0.956363 | 0.853085 |
| Cilium | 1.448232 | 1.960433 | 0.738731 |
| Tetragon | 0.540777 | 0.505876 | 1.068993 |
| Tracee | 1.112594 | 1.989673 | 0.559184 |
| Katran | 0.908281 | 1.139933 | 0.796785 |

OTel and BCC have lower observed ARM native means, despite lower ARM speedup ratios. OTel's292.29/290.48ns eBPF/native pair is compared with3168.74/3088.50ns on x86: the baseline factor is0.09224 and native factor0.09405, leaving speedup near parity on both. BCC native is103.10ns on ARM versus107.80ns on x86, but ARM's94.55ns eBPF baseline has a larger relative advantage over x86's115.89ns baseline. Its below-one ARM result still has the independently localized sys_exit within-ARM regression; lower cross-ISA aggregate native time does not remove that issue. Tetragon's ARM native mean is also lower, and its speedup ratio is actually higher than x86's (relative factor1.06899). None of these three supports a blanket statement that every ARM native mean is higher.

Cilium, Tracee and Katran instead have higher observed ARM native means. Cilium's native factor1.96043 exceeds its baseline factor1.44823. Tracee's native factor1.98967 exceeds baseline1.11259; the existing shape partition places54.4% of its native aggregate difference in the larger raw shape, while exact x86 source-input matching remains missing. Katran has native factor1.13993 while its ARM baseline is lower (factor0.90828); its selected P has no exclusive loop, so the BCC atomic explanation cannot simply be transferred. These numbers localize which comparison is unfavorable without attributing a hardware, compiler, helper or frame cost.

The means use each phase's own observed invocation distribution, attachments and retained instances on different machines. They do not establish identical dynamic work or control for tail chains. Caller durations can include descendants, and the per-program/source identity limitations in earlier steps remain. This arithmetic cannot assign a fraction of the gap to C1/C2/C4, forecast run14, or turn a lower ns mean into a portable architecture speed claim. It does sharpen the original diagnosis: distinguish a smaller relative benefit against an already lower baseline from a higher observed native mean before selecting a source explanation.

No source correction, new timing comparison, benchmark setting, raw counter, acceptance gate or test is introduced. This step runs only offline table arithmetic and required Git publication hooks; no compiler, native-link, generator/simulator, cache replay, check, process collection, guest, image, timing or Spark job ran.


## Run13 throughput anomaly audit (step 25; coordinator00:20Z)

**Tetragon's3.720x is recorded stress-ng throughput under incomplete, still-changing instrumentation, not an equal-work native speedup. BCC's1.392x is a recorded workload-rate change with all23 program rows retained; this audit finds no analogous missing-program/startup-overlap explanation there.** Neither value comes from C1/C2/C4: coordinator records run13 on older root67ca19e0c308 with the runs9-11 P. C1+C4 roote91 is separately accepted for the next queue. No running process, guest, image or Spark was accessed by this audit.

`run13_audit.py` reads the six completed BCC/Tetragon run11/run13 JSON inputs and retained shim logs (including Tetragon's gzip) only. Its input set is pinned so later copied run13 stats-on files do not silently alter this snapshot. `run13-audit-phases.tsv` records per-phase status/program names/counts and input hashes; `run13-audit-workloads.tsv` retains each stressor/sample's operations, rates, durations, return code and command hash; `run13-audit-cases.tsv` summarizes the four stats-off comparisons and full log hashes; `run13-audit-evidence.tsv` pins decisive guest-time lines and verifier excerpts. Full large logs remain in raw storage, unchanged.

| Stats-off case | Recorded baseline/post programs | Median baseline/post sum of stressor ops/s | Recomputed throughput |
|---|---:|---:|---:|
| Run11 bcc__set | 23 / 23 | 624113.81 / 647005.11 | 1.036678x |
| Run11 tetragon__observer | 287 / 287 | 228478.54 / 325977.28 | 1.426730x |
| Run13 bcc__set | 23 / 23 | 505948.02 / 704078.04 | 1.391602x |
| Run13 tetragon__observer | 287 / 85 | 230274.24 / 856512.63 | 3.719533x |

Each throughput is the median of the three samples' summed stressor real-time rates, post divided by baseline. This reproduces the published rounded1.037/1.427/1.392/3.720 values. All recorded stress-ng samples return0, use the same configured stressor sets, and last about180s (BCC syscall samples sometimes180-182s). A successful stress process and top-level app statusok do not establish equal attached policy. Stats are off in these four cases, so zero run_cnt values mean activity is unobserved, not that no program ran. The retained run11 stats-on reference has BCC23/23 program rows (13 positive counters per phase;12 meet>=100) and Tetragon287/287 (32 positive;21 meet>=100). Run13 Tetragon stats-on is not available in this snapshot.

Tetragon run13 loses202 recorded program rows relative to its baseline: generic_kprobe_231->70, generic_retkpro36->8, generic_tracepo6->0, and raw_tracepoint7->0; the seven core rows remain. These are name/type multiplicities, not individual-ID pairing. They establish a materially different program population. The post shim log has90 native replacements in total:83 before the incoming measure_start command,2 between incoming start/finish commands, and5 after finish. Command timestamps are receipt times, not proof of RPC completion. Decisive lines in the uncompressed gzip stream are:

- line4265: guest8833.695067, generic_kprobe load begins; line4266: measure_start arrives8944.406638; that replacement completes at9143.317666 (line4270).
- line4278: another generic_kprobe load begins9148.132821; measure_finish arrives9683.497986 (line4279); the replacement completes9714.687658 (line4283).
- further replacements continue through9790.139907, and another generic load begins at9790.143040, after the measured workloads have finished.

Thus native loading/generation is unfinished when measurement begins and continues across its window; a mere stable-count assumption would not describe this run. The three post stress samples total540.160569s, whereas incoming command times span739.091348s; the difference is not added workload duration and must not be used as an ops/s denominator. Run11 Tetragon also has5 replacements between measurement command receipts, so it was not perfectly quiescent either, but its recorded population reaches287 rather than85. No additional detached-program or app-exit claim is needed: incomplete loading and the missing202 recorded rows already explain why3.720x cannot be attributed to identical native code. This is a startup/completeness defect affecting comparability; the raw throughput remains recorded rather than discarded or rewritten.

The current frozen Tetragon readiness source requests min_programs100 with stable_seconds_override0; wait_for_app_shim_programs returns as soon as its shim-ID threshold is met. A shim registration threshold is not completion of all287 policy programs. This source is read only; no benchmark/framework change or new acceptance gate is introduced. The runtime/generation owner should preserve the existing queue and address the actual incomplete-loading boundary through the already-authorized path, with no app-specific performance shortcut. This audit does not reconstruct the exact internal generator call stack from shim timestamps.

BCC run13 has the same23 name/type rows in both phases and23 replacements, all before measurement. Its last replacement is at759.697334, first measure_start955.917807: about196.22s of separation, with none between measurement commands. Run11 also retains23/23 and finishes replacements before its window. The dominant throughput movement is sockfd: median baseline rate falls from245229.79ops/s in run11 to140360.26 in run13, while median post rises from260837.49 to303522.38. Cap baseline changes351647.74->334591.31 and post359704.86->366280.33; set baseline27717.90->27820.60 and post28459.50->29945.00. This localizes the1.392x ratio's denominator/numerator movement without asserting a host-scheduling, syscall, or code defect. All23 being present does not prove identical dynamic behavior or attachment identity; stats-off cannot provide per-program active counts. BCC's throughput should be read as a workload measurement with its changed baseline rate, not as a measured native instruction speedup.

There are also explicit verification defects in the old post route: BCC has15 stock-pass and8 stock-fail verdicts followed by23 native replacements; Tetragon has22 pass/68 fail across90 replacements. Tetragon error heads include30 Invalid argument,25 Permission denied and13 No space left on device from simulator verification. The last ENOSPC excerpt still contains a verifier rejection (unbounded memory access); the string alone is not evidence the filesystem filled. These are verification results, not proof of detachment, crash, or a specific throughput cause. The audit makes no new verified-safety claim for native programs installed after failed B verification.

Copied host progress logs identify run13's67ca root/0977c4b2 kernel and successful run completion; run11 is the earlier83f826 root and eb774da0 kernel, despite shared P. The runtime/kernel/generation route is therefore not a controlled unchanged system. No conclusion here assigns the cross-run jump to a P optimization or promises that later e91/check5 will fix it. The next evidence is the existing coordinator queue's real complete program population and per-program results, not a new run launched by this lane. No timing, checker, guest, image, Spark job, process collection, source fix or benchmark setting change occurred.

Read-only readiness source locators: runner/libs/app_runners/tetragon.py:35-42 at 1f5ded73840bf0700217ffed8eda3de335bad576, SHA256 6a57ef7dcb355ae5feefd23fcba0fb6515ff08eba46b2122620737497feea96d; runner/libs/rejit.py:331-388 at 1f5ded73840bf0700217ffed8eda3de335bad576, SHA256 7147b74fc2c407f64f92f153d6a5bf0bd0edf3aa027078bde53dd97d00bf73ef. These are source evidence, not a new runtime readiness check.

Guest-wrapper evidence: all four stats-off wrappers log measurement_start/measurement_done for both phases and app_done statusok, followed by normal sysrq Power Off; none records a process-lifecycle error. In particular the Tetragon run13 wrapper powers off at guest9877.107709, after the unfinished-load lines above. This confirms the wrapper can finish successfully despite incomplete policy; it does not certify attachment completeness. Wrapper SHA256: /workspaces/kprog-raw/arm64-spark-run11/spark-9773/logs/20261129T104323Z-bcc_set-stats0.log=d367988c3e8daff285578e609622e83d542bdef1a2da3fdb1ff31c462379d0c2; /workspaces/kprog-raw/arm64-spark-run11/spark-d5fe/logs/20261129T101857Z-tetragon_observer-stats0.log=0bbe0f4a6b11bbd781db849324e1f2ba05e6fad16a5a44c1143f7bf985cff668; /workspaces/kprog-raw/arm64-spark-run13/spark-9773/logs/20261130T220848Z-bcc_set-stats0.log=fceda352468ad6db55991ddc987e288adeeb6648b0705806ead1aad7d2fa7e26; /workspaces/kprog-raw/arm64-spark-run13/spark-d5fe/logs/20261130T203132Z-tetragon_observer-stats0.log=ac9455488d666f71ec6a6413a695aa75097777ad3dbe855ee99c3799e79970ca.


## Clarify readiness and measurement population semantics (step 26)

The run13 audit's85 recorded post rows cannot be explained simply as a fixed start cohort that omitted every later-loaded program. `shim_measure.h`'s finish handler iterates the current registry, queries live program info, and includes newly tracked entries with zero as their initial counters. It skips failed live queries, and skips entries already known inactive at the start. Thus85 is the emitted final live-query set under those rules, not an exact count of attachments or necessarily the start population. The missing202 name/type rows and the logged native-load overlap remain evidence of incomplete policy rather than evidence that those202 programs were all detached.

`phase-snapshot-sources.tsv` pins eleven source blocks and `snapshot_scope.py` reproduces the source-only inventory. The examined readiness, shim and snapshot files are byte-identical at run11 reference efda1c107, service cut5e6c72 and the audit's d1a6a43547 source cut. No runtime socket, process, snapshot command, shim binary or image was invoked or inspected.

The Tetragon readiness path requests100 IDs with zero stability delay. list_progs emits registry entries; the Python helper counts distinct positive IDs. Measurement instead resolves each program's kernel ID and queries live info. Registry enumeration is not a full policy/attachment manifest, and its positive-ID count need not equal the emitted live-query count. The retained logs record command requests but not the actual list_progs response. This pass therefore does not invent which extra IDs satisfied the threshold, label17 specific IDs stale, or reconstruct the exact moment readiness returned.

There is already a native-load lock and a quiet helper; their scopes matter. Each native BPF_PROG_LOAD holds a read lock until its replacement syscall scope exits, which stamps the most recent completion time. The quiet loop returns once that last completion is at least2s old, or its own wait reaches180s. An old completion timestamp does not establish that a later long load is absent. measure_start then takes the write lock, obtains a coherent snapshot after current readers release it, and releases the lock before workload execution. New loads can begin after release. The180s loop cap is not a cap on subsequent lock waiting or total application startup. This explains how per-load snapshot coherence can coexist with the observed cross-phase completeness defect without asserting an exact runtime lock schedule.

Command logging precedes the handler and its quiet/lock waits. The earlier8944.406638 measure_start stamp is therefore not a proven measurement-start return time. The three workload durations total540.160569s; the larger739.091348s request-to-request span must not be substituted into stress-ng's rate denominator. Conversely, the explicit generic load9148.132821 through9714.687658 across the9683.497986 finish request remains the retained overlap evidence; no synthetic race or new execution is needed.

findings.tsv now indexes this as M1, a measurement/startup completeness defect rather than an ISA lowering defect. Its correction belongs at the common runtime/generation completion boundary with the frozen workload and settings preserved. This analysis does not propose a per-app expected-count configuration, a larger arbitrary delay, a framework edit or a new acceptance gate. It keeps the existing raw throughput and queue intact, and does not claim that a completed snapshot or statusok establishes all policy loads. No compiler, native-link, simulator, check, cache replay, process collection, guest, image, timing or Spark job ran; normal required Git publication hooks remain in use.


## C3 final-placement source implementation (one-shot task)

The run13 throughput audit and snapshot clarification above were already committed as d1a6a435471d and 81bf1b99211c. The one-shot task therefore advances C3 as source work only. Tetragon3.720x remains an incomplete-policy/startup measurement defect (287 baseline versus85 recorded post rows and loading across the measured window); BCC1.392x remains a workload-rate measurement with23/23 recorded rows and all native replacements completed before measurement. Neither is evidence for a C3 optimization effect.

`kprog/x86/native_lab/native_link/src/main.rs` now retains each already-resolved ordinary external ARM kernel-mode call as an existing kind2 ARM64_CALL relocation: u32 byte offset, u32 kind and u64 bound target. Its blob reserves four NOP words. The normal shared serializer already writes these16-byte records; `kprog/libnativeloader/src/native_loader_trusted.cpp:2239` already requests the relocation output and its existing parser/transport accepts this kind and slot extent. No new wire type, loader mode, kernel path or configuration is introduced.

The existing kernel relocation implementation (`vendor/linux-framework/arch/arm64/net/bpf_jit_comp.c:2074-2092`, current canonical kernel7647a62dea39) computes displacement from the final executable RX address. A four-byte-aligned target in signed26-word range gets BL in the first word; the remaining three words stay NOPs so a returning call can safely traverse them. Otherwise the existing kind2 path writes its four-word MOVN/MOVK/MOVK/BLR sequence through x10. That far path requires target upper16bitsffff and reports ERANGE otherwise; this change does not extend its address support.

The change follows existing target resolution, including map-specific lookup targets, and precedes unchanged lookup-result postprocessing and call-clobber bookkeeping. Local functions still use internal BL patching, existing inline helper routes remain inline, and proof-mode external calls return through the pre-existing proof relocation branch before this new slot. The relocation vector is local to each ARM rewrite pass, including TBZ expansion retries. NOP slots and their final call replacements add no memory-access load-site annotations. The x86 rewriter, proof object format, entry/return ABI, kernel source, workload and framework are untouched.

Source review compared the complete patch with parent main.rs SHA256338433976030aad0f86c0e20d9c88dadab8661bdfbc1fb13cbfb741ce03b24c8 and reconstructed the changed text from the bounded edits. New main.rs SHA25618b65c4d5f2cc42c72e4764fee0f502ecb92c9af1686de5f7a07f3ad9de8215d. Production code adds13/removes18 lines (net-5); existing tests add17/remove16 (net+1); total net-4. The unused immediate-call/BLR builder functions are removed. Three existing map-binding tests now inspect bound relocation targets instead of a removed immediate-byte pattern; an existing fixture also asserts all four initial slot words are NOPs. No test function or fixture was added, and none was executed.

This is an unbuilt source implementation, not emitted-byte, packaging, runtime or performance acceptance. No compiler, native-link, simulator, test/check command, guest, image, timing or Spark job ran. Required normal Git publication hooks are retained. A16-byte near slot still executes BL plus three return NOPs and can be larger than an old short immediate sequence; no static instruction-count or speedup reduction is claimed. Actual near/far placement, surviving/dynamic call counts and performance impact remain unmeasured. The earlier542 input call sites are not a measurement of new installed runtime calls. This source change cannot explain old run13 receipts.


## Run13 installation windows and defect ledger (one-shot follow-up)

`load_windows.py` inventories every copied run13 app JSON and all six check4 post logs without invoking the runtime. `run13-load-windows.tsv` pins app/log hashes, recorded population and command times; `load-window-evidence.tsv` pins marker and late-load lines. Twelve run13 app/stat slots are represented, including explicit pending rows for results not yet copied. Incoming measure_start timestamps precede handler waits/snapshots and are not exact workload-start times. Completion before the earliest request is sufficient to exclude recorded native replacement overlap; a request-time comparison alone does not prove exact workload overlap or complete application attachment. The Tetragon population deficit and replacements beyond finish give stronger evidence.

At the initial receipt cut, OTel off/on finish13 recorded replacements at guest5126.073394/3365.129840 before start requests5310.165134/3548.858578 (about184s/184s); their final recorded program sets remain12/12. BCC off/on finish23 replacements at759.697334/778.093778 before start955.917807/973.289313 (about196s/195s), with23/23 recorded rows. Tetragon off has90 replacements,7 after start8944.406638 and5 after finish9683.497986; last completion9790.139907 and another load9790.143040 precede shutdown, with287 baseline versus85 emitted post rows. Cilium off has56 completions,4 after start1508.118863, last1845.933875 and a new unfinished load1845.934742; it times out with no completed post result. Cilium on has28 completions through1150.645158, an unfinished load1150.646112, and endpoint generation failure before any post start marker. Tetragon on, Tracee off/on and Katran off/on have no copied completed app JSON at this cut; their status is pending, not clean.

Three exact run13/stat windows are recorded in `tools/perf-track/defects.tsv`: Tetragon off and Cilium off/on. The ledger's old day/app selectors could also match a later run14 on the same date. Its analysis-only reader therefore adds optional batch/stat matching (four lines); old rules retain their old matching semantics. This changes analysis tooling only, not benchmark/runtime/entry code or settings. Cilium's status=error rows are already omitted by the existing board parser, so its ledger entries document failures rather than inventing numeric results. Tetragon's raw3.720 ratio remains present with its defect reason. `versions.py` regenerates runs.tsv and versions.tsv using the existing05-29 parser; raw receipt files are unchanged. No production code changed and no workload, compiler, checker, guest, image or Spark job ran.


Regeneration also exposed that versions.py's version-wide defect_free column inspected only stats-on rows, so an off-only Tetragon defect still left the version marked yes. Its existing predicate now inspects both settings (one analysis-tool line). The per-call aggregation formula and raw ratios are unchanged. The regenerated initial cut contains542 timing rows and190 version/app rows; run13 is marked defect_free=no across the version because its Tetragon off window has a documented defect. OTel/BCC individually retain empty defect reasons, and failed Cilium windows remain nonnumeric.


## BCC cause follow-up (one-shot task)

`bcc-cause-followup.md` and the four `bcc-*.tsv` receipt tables extend the1.392x investigation to both stats settings in runs11/13. The run13 stats-off sockfd baseline has lower CPU seconds and lower operations per CPU second; post has more CPU seconds with nearly the run11 post CPU-normalized rate. Stats-on retains the same13 active rows but measures throughput0.990x. This localizes the asymmetry without identifying an unrecorded host competitor, guest wait or kernel cause. The report lists the exact missing phase-aligned evidence; no experiment or production change was made.


## B generation, blocking installation and source options (one-shot task)

b-generation-options.md reports590 matched load-to-replacement intervals across run13/check4, distributions, app wall spans, generation-versus-verifier failure counts and the exact wait before P installation. The logs do not timestamp B generation separately; these are generation-inclusive upper bounds, with absent per-stage receipts named. loader-wait-sources.tsv pins source blocks; guest-oom-evidence.tsv pins actual compiler OOMs. Four coordinator choices preserve the frozen entry and ordinary P path: a B-only flag, same-generator pre-generation/cache with live verification, existing compiler resources outside the guest, or reducing synchronous generator cost. The report states code scope, timing effect, verdict meaning and limits of background work and quiet/threshold-based completion. None was implemented; no production code changed.


Final copied-receipt inventory at2026-12-01T01:29:56Z: seven run13 app JSONs remain available (OTel/BCC/Cilium both settings and Tetragon off). There are no new copied completed Tracee/Katran windows or Tetragon on; their five slots remain pending, including the OOM-bearing partial Tracee off wrapper. The three exact defect-ledger rows and regenerated timing values therefore need no additional data refresh at this cut. All task changes are analysis/tracking files; no production code, workload, compiler, verification/check, guest, image or Spark job ran.


## Implement the coordinator-selected B cache

post-cache-implementation.md describes the shared post cache, persistent guest-root path,8GiB LRU target, source/context identity, atomic publication, failure reuse and fresh per-load map binding/stock verification. post_cache_test.py passes six offline cache/protocol tests (post-cache-checks.txt). No root or guest was built/started. The coordinator rebuilds the ARM loader/service component, fills the cache with the existing functional check, then retains that same9p root for frozen timing. P producers and native_link are unchanged.
