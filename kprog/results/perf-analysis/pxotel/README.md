# x86 OTel: retained counters and native lookup costs

Offline analysis of `x86_kvm_corpus_20261129_130906_071641`, the OTel stats-on run reported in [x86-reference.md](../../run-ledger-20261201/x86-reference.md). Its image is d29537538491, source 28feb1363, as named in the [rotate receipt](../../x86-rotate-20261129-d295/README.md). The recorded result remains **1.026x**, with eBPF 3168.7 ns and native 3088.5 ns per invocation.

The counters locate almost all charged time at `native_tracer_e`, including the tail-called unwinding chain. Existing code and an earlier captured profile locate substantial residual work in the native unwinder's LPM search, map-in-map lookups, and user-memory reads. Repeated LPM inlining and forced conversion of conditional moves to branches are concrete compiler optimization candidates. The specified run's retained files provide aggregate counters and installed lengths; an instruction-level allocation of its 3088.5 ns is unavailable.

## Specified run: accounting and bindings

The source is the [application result](../../../../corpus/results/x86_kvm_corpus_20261129_130906_071641/details/apps/otelcol-ebpf-profiler__profiling.json). The existing parser, `kprog/docs/archive/native_eval_20260529.py:194-202`, includes records with `run_cnt_delta >= 100` and divides summed time by summed calls. Applying that same arithmetic gives:

| Phase | Recorded programs | Included by existing parser | Included calls | Included time, ns | ns/call |
|---|---:|---:|---:|---:|---:|
| eBPF / baseline | 13 | 2 | 419501334 | 1329292047691 | 3168.743314869 |
| Native / post_rejit | 13 | 1 | 421724832 | 1302497618685 | 3088.501126453 |

The quotient is 1.0259809484053328. The following table keeps every recorded program's counts and times, including the tracepoint below the native parser cutoff. Names are the kernel's truncated names.

| Program | eBPF ID | eBPF calls | eBPF time, ns | Native ID | Native calls | Native time, ns |
|---|---:|---:|---:|---:|---:|---:|
| perf_unwind_sto | 6 | 0 | 0 | 26 | 0 | 0 |
| perf_unwind_nat | 7 | 0 | 0 | 28 | 0 | 0 |
| perf_unwind_hot | 8 | 0 | 0 | 30 | 0 | 0 |
| perf_unwind_per | 9 | 0 | 0 | 32 | 0 | 0 |
| perf_unwind_php | 10 | 0 | 0 | 34 | 0 | 0 |
| perf_unwind_pyt | 11 | 0 | 0 | 36 | 0 | 0 |
| perf_unwind_rub | 12 | 0 | 0 | 38 | 0 | 0 |
| perf_unwind_v8 | 13 | 0 | 0 | 40 | 0 | 0 |
| perf_unwind_dot | 14 | 0 | 0 | 42 | 0 | 0 |
| perf_go_labels | 15 | 0 | 0 | 44 | 0 | 0 |
| tracepoint__sch | 16 | 121 | 263253 | 46 | 93 | 302761 |
| native_tracer_e | 17 | 419501213 | 1329291784438 | 48 | 421724832 | 1302497618685 |
| custom__generic | 18 | 0 | 0 | 50 | 0 | 0 |

Tail calls enter the destination directly; their execution is charged to the attached entry's invocation. These zero destination counters therefore give no per-unwinder execution frequency or latency. The existing cutoff explains the 2/13 versus 1/13 included-program display; the tracepoint contributes only 263253 ns to the eBPF total. The entry and its tail chain are the optimization scope.

The [native-phase shim log](../../../../corpus/results/x86_kvm_corpus_20261129_130906_071641/details/shim-logs/otelcol-ebpf-profiler__profiling.post_rejit.log) records 14 replacement pairs: the 13 measured programs plus the startup `read_task_struc`. Every pair names `/opt/bpf-benchmark/native-bpf/x86_64/otelcol-ebpf-profiler/manifest.json`. Important installed extents are:

| Program | Original JIT bytes | Installed native bytes | Evidence lines |
|---|---:|---:|---|
| native_tracer_e | 3815 | 3665 | 267-269 |
| perf_unwind_nat | 21868 | 16045 | 190-192 |
| perf_unwind_hot | 18424 | 23968 | 198-200 |
| perf_unwind_v8 | 20215 | 15940 | 238-240 |

Program-array updates at lines 186-257 bind all ten `perf_progs` slots successfully: 0/26 stop, 1/28 native, 2/30 hotspot, 3/32 perl, 4/36 python, 5/34 php, 6/38 ruby, 7/40 v8, 8/42 dotnet, 9/44 go labels. Each entry here is slot/native-program-ID. Thus slot 1 resolves to the native unwinder in this run's load log.

Actual loaded map shapes come from that log, rather than source defaults:

| Map | Type | Key bytes | Value bytes | Max entries | Log line |
|---|---|---:|---:|---:|---:|
| metrics | percpu array | 4 | 8 | 99 | 52 |
| perf_progs | program array | 4 | 4 | 10 | 62 |
| per_cpu_records | percpu array | 4 | 5000 | 1 | 76 |
| unwind_info_arr | array | 4 | 12 | 16384 | 100 |
| pid_page_to_map | LPM trie | 16 | 16 | 1048576 | 126 |
| kernel_stackmap | stack trace | 4 | 1016 | 16384 | 160 |
| stack_delta_pag | hash | 16 | 8 | 65536 | 168 |

## Code path carrying the charged work

`vendor/bpf/otel/support/ebpf/native_stack_trace.ebpf.c:665-678` gets PID/TID and time, then calls `collect_trace`. In `tracemgmt.h:725-786`, that path resets the per-CPU record, gets the command name and kernel stack ID, reads sampled registers, checks PID information, resolves the mapping/interpreter and tail-calls the selected unwinder. `native_stack_trace.ebpf.c:606-660` repeatedly resolves stack deltas and unwind information, reads user memory, advances the stack and resolves the next mapping. `tracemgmt.h:437` is the mapping LPM lookup; `get_next_interpreter` consults `interpreter_offsets`.

The retained staged P is `vendor/build/native-bpf/x86/stage/otelcol-ebpf-profiler/otelcol-ebpf-profiler.native.o`: 2704072 file bytes, SHA-256 `e2a2e2dccd2357e34bc9d24ae858abf1ffa17939ad72029c7624f4ac3e22042c`, 531233 executable-section bytes. The [image comparison](../../x86-verify-20261201/head-image/image-vs-head.json) records executable-section equality with d295 for all 112 staged native objects. That receipt establishes P code provenance; the later staged file is not a dump of this run's final linked body.

ELF symbol/relocation inspection gives the following static source-object facts:

| P symbol | Bytes | Mapping LPM relocations | User-read relocations | Generic map-lookup relocations |
|---|---:|---:|---:|---:|
| native_tracer_entry | 6213 | 2 | 0 | 18 |
| perf_unwind_native | 28346 | 4 | 24 | 110 |
| perf_unwind_hotspot | 38957 | 28 | 77 | 59 |

These are pre-LTO relocation sites, including branches and unrolled copies. They are not dynamic call counts. P also contains guarded debug-print sites; the specified source's LTO folds immutable values, so those source relocations alone do not establish installed logging cost.

## Existing profile: where lookup work resides

The following evidence is a separate observation, **profile-20261128T033629Z**, image 6b88c0ba4c22, source 404dd3a1db63. Its [diagnosis](../../x86-otel-perf-20261127/profile-20261128T033629Z/diagnosis.json), [code comparison](../../x86-otel-perf-20261127/profile-20261128T033629Z/code-comparison.json), [disassembly](../../x86-otel-perf-20261127/profile-20261128T033629Z/native-unwinder.dis), and [symbol sample table](../../x86-otel-perf-20261127/profile-20261128T033629Z/pmu-symbol-deltas.tsv) are retained. Its native unwinder extent, 16045 bytes, equals the specified run's logged extent; matching length does not establish byte identity across the two images.

| Existing profile group | eBPF sampled periods per entry | Native sampled periods per entry |
|---|---:|---:|
| perf_unwind_native body | 783.51 | 2393.85 |
| kernel trie_lookup_elem | 2151.94 | 0.00 |
| array_map_lookup_elem | 110.05 | 93.67 |
| hash-named functions | 574.16 | 515.15 |
| copy_from_user_nofault | 1352.93 | 1424.69 |

The native trie search is imported C inside the unwinder; zero samples at the external trie symbol therefore do not mean zero search work. Actual captured native code has four fewer external trie calls while retaining four inline search sites. At installed native address `0xffffffffc0609b57`, the code loads the map, then maximum prefix, data size and root at map offsets 0x180, 0x188 and 0x120. The node loop at `0xffffffffc0609bcc` checks prefix length, compares key bytes with XOR/BSWAP/SHRX, remembers a matching node and follows the selected child. The sequence at `0xffffffffc0609be3-0xffffffffc0609c41` contains runtime width decisions and repeated conditional branches. This is the concrete code behind the shifted symbol attribution.

The same captured native unwinder has 3853 instructions and 762 stack-operand instructions; its JIT counterpart has 5019 and 637. Both have 72 static generic map-lookup calls and 24 user-read calls. Native additionally has four `kprog_htab_elem_k16` and four `kprog_htab_elem_k8` calls. The generic calls cover map-in-map selection and inner-array lookup in stack-delta resolution. Thus smaller native text still retains repeated trie traversal, hash/array lookups, user-copy helpers and stack traffic. Stack operands include locals and keys as well as spills.

The samples locate candidate costs in that captured observation. They do not assign nanoseconds, path frequencies or a causal fraction to the specified d295 run.

## Concrete compiler follow-up

1. **LPM body sharing and code generation.** At source 28feb1363, `perf_context_lto.cpp:59-86` imports the common `__kprog_lpm_lookup` C body; `importC` marks imported definitions `AlwaysInline` at line 133. Unrolled callers consequently receive repeated node-search bodies. Actual map key size 16 permits a 12-byte/96-bit search specialization when the bound map facts reach this compiler. Preserve actual map identities, lookup results and the original algorithm when reducing duplicated bodies or generic width decisions. The existing code-size work already contains a common sharing candidate, c65431c7d plus its accounting correction 3056decf2; its [retained receipt](../../code-size-current-20261129/README.md) reports the captured hotspot kernel body 23910 to 14109 bytes, with all 28 calls sharing one 431-byte callee. This is code-size evidence for that other captured input.
2. **Conditional-move policy.** The d295 loader explicitly supplies `--x86-cmov-converter-force-all` (`native_loader_context_lto.hpp:45`); P compilation supplies the corresponding backend flag in `vendor/bpf/Makefile`. The existing [offline comparison](../../code-size-current-20261129/selects-v2.json), source c87f6f4469ac, used one captured hotspot input with identical frozen values/LPM bindings: forced branches produced 22916 function bytes, 4901 branch bytes and zero conditional-move bytes; LLVM's normal cost model produced 21776, 4298 and 160 respectively. This identifies a specific policy and affected instructions. Its effect on d295 workload time remains unmeasured.
3. **Residual helper work.** The 72 generic lookups and 24 probe-read-user sites in the captured native unwinder are precise remaining locations for compiler inspection. Actual inner-map binding/shape and memory-access semantics must survive any LTO change; removing application lookups or user reads would change the work. The current material supplies static sites rather than a per-site dynamic latency ranking.

These follow-ups fit the design's LTO sentence: the linker binds and inlines maps, helpers and relocations, then performs whole-program optimization while preserving semantics. Performance implementation, image changes and timing remain frozen; this task changed only this receipt.

## Retained material and completion boundary

The specified run directory contains six files: metadata, result/progress, application JSON and the two shim logs. They retain all program counters, workloads, program-array writes and load lengths above. Its metadata contains no source commit or image digest; the rotate/reference receipts supply those associations. The retained run directory contains no installed native/JIT bytes, link-cache plans, map-content snapshots, unwind-frame counters, debug-exporter profile contents, or instruction/branch samples. The launch log requests `KEEP_WORKDIRS=all`, but the six-file result itself supplies no retained path to those guest workdirs. Older/newer observations cited here each keep their own run/image identity.

The existing artifacts therefore locate the entry/tail-chain accounting and concrete LPM/helper/code-generation costs. They cannot determine how much of this run's 3088.5 ns each lookup, read, branch or frame consumed, or establish that a proposed compiler change reaches 1.2x. Completing that causal allocation would require material absent from this run's retained files. No replacement measurement was made.

Reproducible extraction, source SHA/size records, complete per-program counters, binding lines and ELF relocation summaries are retained on the PVC in `/workspaces/kprog-raw/pxotel/{analyze.py,analysis.json,analysis.log}`. `analysis-attempt1.log` preserves an initial parser failure on an unnamed map; the completed extraction accepts empty map names. Validation reconciled all 26 program records, 14 replacement pairs, ten program-array writes and the existing 1.026x arithmetic. No production code, benchmark settings, reported numbers or verifier results changed; no timing, profiling, compilation or benchmark execution was performed.
