# OTel arm64 context and helper attribution

This offline analysis locates the sampling-context conversion, helper-call representation and register-copy instructions in retained OTel inputs. The retained run records give the installed entry's size and counters; they leave its final instructions and individual instruction costs open. The reported OTel ratio stays 1.183. Run 17 stays 1.0587004968250813 (rounded 1.059).

## Inputs and counts

[audit.json](audit.json) records object, function and source hashes, the raw counters, installation-log lines and static call counts. The read HEAD is `6f06737c12831b7158a72b5bee222242fd51e6d4`. The seven inspected production files equal root i's source commit `5aac302f8b5727f564252445d048fffe06724447` byte for byte. Root i's build receipt is [root-i-build/result.json](../../bench-path-diff-20261201/root-i-build/result.json); run 17's image is `248a36b5d66f`, staged at `2d580b5303`.

| Record | Run identity | OTel eBPF/native | Active eBPF/native | Native installations |
|---|---|---:|---:|---:|
| Frozen reported number | qemu May 30 pooled: `arm64_qemu_corpus_recorded_20260530_vmclock_000004_620570` and `arm64_qemu_corpus_recorded_20260530_vmclock_000004_656648` | 1.183 | see original two records | see original two records |
| Spark run 17, root i | `arm64_qemu_corpus_19700101_000002_852634` | 1.0587004968250813 | 1/1 | 13 |
| Spark run 19, root i-prev2 | `arm64_qemu_corpus_19700101_000003_102906` | 1.021 | 1/1 | see original run receipt |

The reported value is the pooled two-run value from [stats.tsv](../../arm64-stats-20261201/stats.tsv), rather than the 1.215 of the second individual run. The raw run 17 app JSON records baseline ID 16: 56,860,889,600 ns / 217,570,218 calls = 261.3450044895391 ns; native ID 45: 53,805,915,824 ns / 217,966,094 calls = 246.8545214376324 ns. `native_tracer_e` supplies every counter above the existing 100-call threshold in both phases. The run 17 shim log lines 260-262 pair original ID 44, 4112 bytes, with installed native ID 45, 2968 bytes. All original program rows remain in [programs.tsv](../../arm64-slow-attribution-20261202/programs.tsv).

Counts before / after this task: OTel active eBPF/native 1/1 -> 1/1; native installations 13 -> 13. Production lines changed 0; performance runs 0; guest runs 0; stock-verifier loads 0; native-object builds 0. Other applications retain their existing records.

## Sampling register pointer: exact locations

At root i, `vendor/bpf/otel/support/ebpf/tracemgmt.h:758-766` selects `*(struct pt_regs **)ctx` for `TRACE_SAMPLING`, then passes it to `get_usermode_regs`. Helpers and tail calls continue to receive the original context. The historical `bd6fae74be` header passes `ctx` directly. The retained comparison object is the December 1 rebuild of that historical recipe with `-ffixed-x26`; it is a compilation input comparison, distinct from the machine code installed during the May measurements.

The existing disassemblies show the following complete pstate-test sequences. Addresses are object offsets; x19 retains the entry context.

```text
run17, ordinary branch:           historical-source rebuild, ordinary branch:
1ab60  ldr x9, [x19]              1dd40  ldr x8, [x19, #0x108]
1ab64  ldr x8, [x9, #0x108]       1dd44  tst x8, #0xf
1ab68  tst x8, #0xf               1dd48  b.eq 0x1dfd4
1ab6c  b.eq 0x1ae38
```

The debug branch has the equivalent extra pointer load at `0x1ae28`; the old direct pstate load there is `0x1dfc8`. These are two static sites on alternative branches. A path through one of these tests adds one 8-byte load and one address dependency in the run17 input. The six copied state registers retain offsets pc `0x100`, sp `0xf8`, fp `0xe8`, lr `0xf0`, r22 `0xb0`, r28 `0xe0`; run17 loads them through x9 at `0x1ae40-0x1ae7c`, the old input through x19 at `0x1dfe0-0x1e014`. The conversion changes the address base, preserving those field offsets.

The corresponding embedded LLVM input is present in the retained run17 object's `.llvmbc` section (628,040 bytes). Its `native_tracer_entry` calls `collect_trace.86` with origin 1. That function's block 90 loads a pointer from its context, merges it with the other-origin case at block 95, and supplies it to `get_usermode_regs.92`. This explicitly retains the physical-pointer type before LTO. The historical-source comparison object has zero embedded-IR bytes.

The timing path reaches context/frozen-data LTO through `native_link/src/main.rs:437-445`, which calls `frozen_ir::specialize`, rather than the loader header alone. `frozen_ir.rs:37-46` requires kernel-link mode, embedded IR, and frozen values or LPM map types or XDP type 6. OTel is PERF_EVENT type 7: the actual frozen/map facts decide whether this re-emission runs. The original link plan is needed to establish that decision for this entry. The retained historical-source object, with no embedded IR, takes the machine-code path.

When selected, the context compiler performs O3 before inspecting context loads (`kprog/x86/perf_context_lto.cpp:477-478`). Its pointer-load guard at lines 496-510 preserves an existing pointer-typed load of the physical regs/data slot. For public scalar fields, lines 513-529 load the physical view and change the field address. It then runs the second O3 pipeline at lines 581-588. Thus the current source contains the guard against converting an already physical pointer twice. A second conversion is not established by these retained inputs. The installed register-load sequence requires the run17 optimized proof or final blob, which the inspected run receipt does not contain.

Sources: [run17 disassembly](../../arm64-slow-attribution-20261202/disassembly/otelcol-ebpf-profiler-native_tracer_entry-run17.txt), [historical-source disassembly](../../arm64-slow-attribution-20261202/disassembly/otelcol-ebpf-profiler-native_tracer_entry-may-source.txt).

## Helper representation and copied registers

| Entry input quantity | Historical-source rebuild, fixed x26 | Run17 input |
|---|---:|---:|
| Entry bytes / instructions | 4780 / 1195 | 4340 / 1085 |
| Stack frame bytes | 496 | 160 |
| Stack memory instructions (one LDP/STP counts as one) | 163 | 152 |
| Register-indirect helper BLR sites | 65 | 0 |
| Named external CALL26 sites | 2 memset | 62 helpers + 2 memset |
| Embedded IR bytes | 0 | 628040 |

The fresh disassemblies match the existing receipt after the input-path banner. Counts use the ELF symbol extent, excluding alignment after the function. Every old BLR has a nearby literal helper-ID definition. Its ID histogram and the new relocation-name histogram are recorded in audit.json. Static helper sites are:

| Helper (ID) | Historical-source BLR | Run17 named CALL26 |
|---|---:|---:|
| map_lookup_elem (1) | 18 | 20 |
| map_update_elem (2) | 3 | 3 |
| ktime_get_ns (5) | 3 | 3 |
| trace_printk (6) | 29 | 27 |
| tail_call (12) | 3 | 2 |
| get_current_pid_tgid (14) | 1 | 1 |
| get_current_comm (16) | 2 | 2 |
| perf_event_output (25) | 1 | 1 |
| get_stackid (27) | 2 | 2 |
| get_current_task (35) | 1 | 1 |
| probe_read_kernel (113) | 2 | 0 |

The helper form includes a concrete second difference beyond naming. `vendor/bpf/native-helpers.h:217-235,270-271` expands kernel reads into volatile native loads. In the sampled-kernel-mode fallback, the old object calls helper 113 twice: `0x1dd78` reads the task stack pointer (8 bytes), then `0x1ddac` copies pt_regs (336 bytes). Run17 reads the stack pointer at `0x1ab8c`; `0x1aba4-0x1ac4c` contains 42 eight-byte loads for that register copy, with a pstate test interleaved. These volatile loads and the empty asm value barriers are explicit P operations. Dropping unused volatile register reads would change that P; it is not a semantics-preserving LTO deletion. The retained counters give no frequency for this fallback branch.

Named CALL26 at input stage also does not mean one final direct BL per helper. `native_link/src/main.rs:1445-1450,2498-2500` emits one to four immediate-materialization instructions plus BLR x10 for a remaining ordinary helper. Known current-task calls, tail calls and suitable map forms already have their own binding/inline paths at lines 2405-2498. The 27 trace_printk input relocations likewise count static sites before frozen-data LTO; they are not a record of executed debug calls. The current embedded attributes are `target-cpu=generic`, `tune-cpu=neoverse-n1`, `+lse,+reserve-x26,+v8a,-fmv,-fp-armv8,-neon,-outline-atomics`.

## Optimization locations and retained-material boundary

The concrete LTO opportunity is eliminating a remaining generic helper/map dispatch through its existing concrete binding or inline form, where the run's actual plan supplies the facts. The ordinary helper expansion above identifies the instructions such a binding could save. The compile-flag location retains Neoverse N1 scheduling; target-specific scheduling is another future compiler input to examine. Neither location has an instruction-cost measurement in the retained OTel records. Both locations remain frozen for this task.

An unconditional direct BL to an external helper would additionally need the final allocation address or an applied relocation. The existing benchmark upload has `relocs_path_fmt = nullptr` (`native_loader.cpp:256`), and its relocation parser accepts the x86 rel32 kind at line 610. A linker-only CALL26 change does not supply this missing upload support. Removing the sampling-pointer load would change the physical address read; removing volatile fallback loads would change P. These are outside an ordinary semantics-preserving optimization of the retained P.

For site-specific attribution the needed retained materials are: the selected `native_tracer_entry` optimized proof, when re-emission ran; its immutable-global and map-type facts; the native-link plan with actual helper/map targets; and the installed blob. The loader writes those build products under the guest's `/tmp/native_kernel_link_cache` (`native_loader.cpp:451,3100-3160,3184-3211`); the inspected run17 app JSON and shim log retain IDs, lengths, addresses and counters, rather than those products. The baseline JIT's installed instruction bytes and branch-frequency/profile data are also absent from these two records. On successful re-emission, `frozen_ir.rs:115-120` saves the exact optimized proof as `<link-output>.frozen.proof.o` and removes intermediate compiler files. That proof and its plan/blob are concrete existing-cache targets. This analysis reads the named Workspace receipts and objects and makes no claim about uninspected guest files.

The existing source-overlay comparison remains [run19](../../arm64-spark-run19-20261202/numbers.md): it restores the historical OTel tracemgmt.h while retaining root-i helper headers, build recipe, loader and context compiler ([build receipt](../../arm64-root-i-prev2-20261202/README.md)). Its 1.021 belongs to that run. It supplies no separate timing for the sampling-pointer load or helper representation. The historical-source full-recipe comparison object lacks embedded IR, so frozen_ir skips re-emission for that object; the source-overlay build uses root-i's embedded-IR recipe. Those two historical builds therefore describe distinct inputs.

The analysis is complete at the retained-material boundary. A future authorized optimization can begin from any already retained run17 `.frozen.proof.o`, link-plan and blob files, if available, and inspect which of the existing helper/map bindings survived. The current receipts support the exact static locations and counts above, while leaving each site's nanosecond contribution and ability to reach 1.2 open. All reported numbers stay as recorded.

## Reproduction

The static reader is retained at `/workspaces/kprog-raw/paotel/audit.py`; run from the repository with `taskset -c 18 python3 /workspaces/kprog-raw/paotel/audit.py < /dev/null`. It reads existing ELFs, the seven pinned source files and the run17 JSON/log; its disassembly command is `llvm-objdump-18 -dr --mattr=+lse --no-show-raw-insn --disassemble-symbols=native_tracer_entry <object>`. The JSON includes their hashes. The IR was read by extracting `.llvmbc` and running `llvm-dis-18`; compiler intermediates were removed after inspection. All task files are result receipts. Performance, compiler, loader, kernel and application sources are unchanged.
