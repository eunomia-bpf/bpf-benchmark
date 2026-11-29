# ARM run 8 versus run 9: per-program regressions

Followed coordinator resume `2026-11-29T04:19Z`, after the baseline-scope correction `2ad2e7c21`. This takes priority over items c–e of the 15:52Z block. The committed recipe `40129f640` reads retained hardware records only. Execute `taskset -c 16,18 python3 kprog/results/arm64-run8-9-regressions-20261129/compare.py`.

`comparison.json` retains every stats-on counter row, all zero-count programs, native installations and original-tag matches. All six cases are app ok; every measured native row has an installation receipt. Tracee installs 169 entries in each run, BCC 23 in each; Cilium installs 99 then 64. Cilium run 8's late load failure remains in the report and is separately analyzed in `../arm64-cilium-loadtime-20261129/spark-summary.md`.

| Application / original tag / kernel name | Calls run 8 / run 9 | Native ns/call run 8 / run 9 | Native bytes run 8 / run 9 | Change in contribution to app mean (ns) |
|---|---:|---:|---:|---:|
| Cilium `5aab4cb104333426` / `cil_from_contai` | 584,590,642 / 402,920,387 | 969.439 / 1314.707 | 2464 / 952 | +345.267 |
| Tracee `63696dbb67b3069f` / `tracepoint__raw` | 882,467,971 / 596,222,248 | 256.543 / 580.393 | 368 / 368 | +68.607 |
| Tracee `05d409944483a869` / `trace_sys_enter` | 882,941,481 / 596,560,618 | 218.055 / 334.566 | 7344 / 7392 | +24.736 |
| Tracee `69b76d052177f5ff` / `trace_sys_exit` | 882,467,965 / 596,222,230 | 211.801 / 282.142 | 7376 / 7424 | +14.948 |
| Tracee `6adf12726ae8f38c` / `tracepoint__sch` | 116,282,183 / 84,187,420 | 227.583 / 300.505 | 8256 / 8304 | +2.642 |
| BCC `0704c0b615b10245` / `sys_exit` | 2,418,375,346 / 1,410,653,958 | 84.800 / 98.135 | 1088 / 504 | +5.718 |
| BCC `045c6cb182381f25` / `sched_switch` | 133,159,626 / 93,266,418 | 104.854 / 141.028 | 1536 / 1112 | +1.542 |

The complete native means are Cilium 969.439→1314.707, Tracee 203.133→315.587, BCC 97.457→105.165 ns/call. Baseline means also move: Cilium 988.439→1081.261, Tracee 334.180→399.746, BCC 94.595→95.155. Contribution changes include the changed invocation mix; they are not isolated compiler costs. Kernel names can truncate different functions, so native groups retain original BPF type/tag/name/translated length. Baseline name grouping does not establish tag or attachment identity.

Source inspection narrows the next code comparison. The current BCC manifest binds `sys_exit` to `syscount.native.o:sys_exit`, and `sched_switch` to `runqlat.native.o:sched_switch`; Cilium binds the hot entry to `bpf_lxc.native.o:cil_from_container`. Tracee's manifest has an ambiguous `tracepoint__raw` entry without an explicit symbol, so that tag's full entry must be resolved before attributing its cost to one source wrapper. Source raw-syscall wrappers perform compatibility checks and tail calls; identical entry sizes alone say nothing about the work performed by their targets.

The suggested common-path candidates remain hypotheses. `ee7f45f55` invalidates caller-saved map facts after native calls; `ab9b772c8` additionally clears LR, which BL/BLR overwrite. Current ARM join handling clears all map facts at branch targets (or every word if an indirect branch exists); x86 `f4c989f4c` instead preserves agreed incoming identities. `9c45af5ce` externalizes mutable local globals to bind application data maps. These source facts do not show which candidate executes on these hot paths or establish that prior native work was correct. No source repair or performance claim follows from this counter comparison alone.

Actual installed machine code for both runs is still needed to distinguish generic map dispatch, corrected CO-RE behavior, written globals and callee work. The local raw Spark trees retain counters and shim logs, not installed instruction bytes. The current local stage holds static native P objects, which are not load-time-specialized installed code. Read-only SSH to `root@spark-9773` was denied (`publickey,password`); the existing configured access and retained run-8/run-9 code locations have been recorded as a coordination dependency. No credentials are printed or guessed, no second source/build tree is created, and no image is rebuilt. Continue code attribution using retained code when available, while preserving all current evidence and the frozen measurement protocol.

The 04:19Z follow-up resolves the ambiguous Tracee entry. `resolve_tracee.py` (`0fff37998`) applies `kernel/bpf/core.c:bpf_prog_calc_tag` to the existing ARM BPF object: map LD_IMM64 references acquire libbpf's pseudo-map register, both map-immediate halves are zeroed, and the kernel SHA256 tag is computed. The 29-instruction `tracepoint__raw_syscalls__sys_enter` matches `0de68a30ef7f7a4c`; the 36-instruction `tracepoint__raw_syscalls__sys_exit` matches `63696dbb67b3069f`. Each tag occurs exactly once in each run's matched native groups. `tracee-entry-resolution.json` retains the original and normalized instruction bytes and matching counters. This is program identity evidence, using the kernel's own semantic tag algorithm.

`source_audit.py` (`948612322`, section-call refinement `4b583f0ac`) records seven current static ARM entries, their relocations, raw disassemblies and all 77 baseline-shape comparisons in `source-audit.json`. In particular, BCC `sched_switch` is a 28-byte wrapper calling the local `handle_switch` body through a section relocation; both bodies are captured. Tracee `sys_exit_init` and `sys_exit_submit` are also captured for the raw-exit tail-call path. These P objects precede load-time LTO and installed relocation.

| Entry | Baseline shape ns/call, run 8 → 9 | Native ns/call, run 8 → 9 |
|---|---:|---:|
| Tracee raw syscall exit | 441.884 → 472.952 | 256.543 → 580.393 |
| Tracee raw syscall enter | 179.205 → 176.332 | 138.994 → 141.288 |
| BCC syscount exit | 75.069 → 76.787 | 84.800 → 98.135 |
| BCC runqlat switch | 122.364 → 146.621 | 104.854 → 141.028 |

The baseline rows match name/JIT length/translated length; their original baseline tags remain a separate capture gap. The exit-specific Tracee increase remains the clearest next code target. Its current static wrapper reads `pt_regs.syscallno` at 280 and `task_struct.thread_info.flags` at 0, matching the original BPF instructions whose tags match both runs. Its direct references are `sys_32_to_64_map`, `sys_exit_init_tail`, current-task, map lookup and tail call; written local-global binding belongs to reachable target analysis. The raw exit entry's 368-byte installed lengths cover the entry itself, while invocation time can include tail-target execution. Equal lengths alone leave instruction and target identity open.

The run records also describe different host serving states: run 8's README records DeepSeek paused during timing, and run 9's README records it kept serving. Both raw runs and their measurements remain as recorded. Baseline shifts and serving state are context for causal attribution; identifying a compiler defect still requires the old/new specialized code and live binding facts.

Source provenance further bounds the candidate list: ARM branch-target fact clearing is from `847d1028d` (11-22), preceding run 8; the entry-only lookup-site selection is from `a04e31ae9` (11-22), also preceding run 8. Both mechanisms may interact with later code generation. Their presence by itself does not identify a run-8/run-9 change. The next comparison should include the actual root wrapper, Tracee tail targets and BCC local body, alongside map dispatch and CO-RE/data-map bindings.

A common ARM dispatch defect is now reproduced and repaired in source (`d573e0f07`, `976e15e94`). The smallest fix removes the entry-only qualifier from the two existing known-map selection/inner-map propagation conditions. Existing map-register validity, call clobbers, branch joins, map-name matching, target selection and postprocessing provide the same facts throughout the native call closure. Compiler flags and application selection stay as recorded.

The concrete source entry is BCC `runqlat.native.o`: `sched_switch` calls local `handle_switch`, which freshly loads named `start` and `hists` maps before lookup calls. The retained x86 `sched_switch` plan in `runtime-plan-audit/runtime-plans.json` also records these named hash lookup facts; ARM runtime addresses and installed code remain a separate capture. Previously ARM's `&& is_entry` qualifier bypassed those facts in the local body. The generic kernel helper (`kernel/bpf/helpers.c:44`) dispatches through `map->ops->map_lookup_elem`, while verifier fixup (`kernel/bpf/verifier.c:23894–23942`) selects generated lookup code or the map operation directly. The existing x86 linker likewise selects named lookups throughout the closure. This establishes an extra generic dispatch in the ARM common path. Its contribution to the measured run-8/run-9 change remains open.

The focused regression constructs an actual two-function AArch64 ELF and passes it through ordinary reachability discovery and kernel rewriting. It checks the emitted call-target instructions against distinct generic/typed addresses. Before the fix, the typed-target assertion fails and the existing sixteen tests pass (`callee-before.json/stdout/stderr`, 23.901 seconds including compilation). The extended fixture also checks an ARRAY_OF_MAPS result followed by the inner hash lookup in the same local function. After the fix, all seventeen tests pass (`callee-after.json/stdout/stderr`, 23.158 seconds including compilation). These are link-selection regressions; native kernel execution and corpus performance remain pending.

`check_callee.py` executes the existing Make `native-link-tests` target with its ordinary release/j1 settings, on CPUs16/18 under imageSH and the established 48GiB cap. Both runs report the canonical 2,791,768-byte production linker byte-equal before/after. The two-line production fix plus one focused ELF test remain source-only; the existing images and baseline measurement stay as recorded. The full diff from before this step adds 54 test lines and changes two production conditions. The fixture covers both changed conditions through real ELF relocation/rewrite behavior using the existing object library. Image/component publication follows the coordinator's explicit rotate release, then applicable runtime checks.

The written-global follow-up (`global_audit.py`, `a300ec8a7`/`340ae78c8`) decodes the existing embedded LLVM IR in place. `global-audit.json` preserves the first pass; `global-audit-v2.json` adds module-wide references and store candidates for local mutable data. Both passes execute successfully with empty LLVM stderr. This is textual IR/source analysis; pointer escapes and indirect/tail targets retain their separate scope.

| Selected current ARM entry | Direct named-function closure | Referenced local data |
|---|---:|---|
| Tracee raw syscall exit | 5 functions | — |
| Tracee `sys_exit_init` | 21 | — |
| Tracee `sys_exit_submit` | 48 | `type_size_table`, read by `save_args_to_submit_buf` |
| Tracee `trace_sys_enter` | 43 | — |
| Tracee `trace_sys_exit` | 43 | — |
| BCC `sched_switch` / `handle_switch` | 11 / 9 | `zero`, passed to map initialization |
| Cilium `cil_from_container` | 38 | — |
| BCC syscount `sys_exit` | 5 | — |

Each of these nine selected entry closures has zero direct store/atomic-update candidates to local mutable globals in the captured frontend IR. Module-wide, Tracee's actual store to `alerted_find_vma_unsupported` occurs in `find_vma` (IR line33792), outside the selected direct closures. This is the flag identified by the earlier writable-storage fault in `native-local-data-20261128/README.md`; that repair retains its independent correctness evidence.

Source review matches the remaining local references: `common/buffer.h:574–614` defines and reads `type_size_table`; `runqlat.bpf.c` supplies the zero-value histogram template, and `maps.bpf.h:10–23` passes its `const void *init` to `bpf_map_update_elem`. The module's other local initializer, Cilium `device_mac.__zero_mac`, is used by `device_mac`, outside `cil_from_container`'s direct closure. A mutable LLVM declaration alone therefore supplies insufficient evidence to attribute the hot-entry slowdown to the written-global binding change `9c45af5ce`.

The next decisive comparison remains the old/new specialized instructions, runtime binding plans and tail targets. This report narrows one candidate through actual current IR and source; it establishes neither machine-code equality across images nor a timing effect. Production source, products, images, compiler flags, frozen benchmark and prior raw runs stay as recorded in this follow-up. The common local-map dispatch repair `976e15e94` remains source-only with seventeen passing tests, ready for the released batch build.

Coordinator07:19Z supersedes the older pending-build and x86-measurement status above: `976e15e94` is deployed in ARMf432, hardware run10 is running, and the x86 Tetragon item is closed as a shared shift without another rotate. The local f432 six-app TCG check finished07:16:08Z: five apps ok and Cilium startup error (`../loader-phase-diagnostics-20261129/arm-six-app-functional-result.json`,53daca598). Tracee completed with34 native installations/zero captured native-load failures; that functional observation does not resolve its hardware timing change.

The07:19Z Tracee raw-exit follow-up uses published reader `raw_exit_audit.py` (caada9c50). `raw-exit-current-review.json` retains the matching63696dbb group, both runs' separate tail-target counter rows, current static instruction bytes/disassemblies and exact tail-emitter source atb993404db/989b76dd6/HEAD. The current image's Tracee P object under `.cache/qemu-arm64-root/artifacts/user/native-bpf/arm64/tracee/` is byte-equal to the canonical stage. Static symbol sizes are132B for raw exit,1448B for `sys_exit_init`,10368B for `sys_exit_submit`; these precede load-time LTO and are not the installed368B entry.

The common ARM tail-call emitter source is identical at all three revisions. It checks the program-array bounds, tail-call limit and populated target before jumping through the selected program, matching the corresponding checks in `arch/arm64/net/bpf_jit_comp.c:emit_bpf_tail_call`; frame restoration follows the native ABI. Source identity does not establish installed binding identity. Both runs have zero separate counter deltas for `sys_exit_init` and `sys_exit_submit`, which does not exclude their work from tail-called entry timing. Installed target sizes are1976/1976B for init and12104/12152B for submit; their instructions and live slot selections still need comparison.

A recursive local search found no path named `root.run8-20261126` under `/workspaces/kprog-raw`. The retained Spark root subtrees contain corpus results/shim logs; the run8 image log records sourceb993404db but supplies no executable bytes for this comparison. Previously attempted read-only root SSH was denied. The required collection input is the retained run8 Tracee object plus old/new specialized raw-exit and tail-target instructions/binding plans/program-array slots, or the existing supported read route to them. No second root/image/build was created, no timing rerun was launched, and no speculative common-path change is justified by this partial code evidence.

Coordinator08:18Z supplied the missing P objects under `/workspaces/kprog-raw/arm64-spark-objects-20261129`; this supersedes the missing-static-object status above. The Tetragon map-identity repairefda1c107 is built into ARMimage83f8 and root1bdb9da55; its one frozen functional batch2143851 is running before runtime closure. The following Tracee work is read-only while that batch runs, with no image/source mutation.

Published reader `compare_tracee_objects.py` (07b52247e) compares supplied run8/run9/current P and retains nine raw disassemblies plus `tracee-objects-review.json`. All reader commands return0. Raw exit is132B with identical instruction bytes and relocations in all three objects. The tail targets differ: static `sys_exit_init` is1444→1448B and `sys_exit_submit`10312→10368B; run9/current sizes agree. Whole objects, `.text` and embedded `.llvmbc` differ from run8. Tail-target differences include changed task-field address constants, which require comparison with the kernel layout and the old loader's treatment of CO-RE. These are pre-load-time objects; this result does not establish installed wrapper equality, target selection, extra executed work or a timing cause.

Reader `compare_tracee_layout.py` (476ec11cd) decodes five actual ADD instructions in `sys_exit_init` and compares their offsets with `pahole` output from the single ARM kernel. `tracee-layout-review.json`, raw task-struct layout and reader stdout retain it; both commands return0.

| Task field | Run8 static offset | Run9/current static offset | Actual ARM kernel offset |
|---|---:|---:|---:|
| group_leader | 48 | 2320 | 2320 |
| real_parent | 40 | 2272 | 2272 |
| pid | 28 | 2256 | 2256 |
| thread_pid | 16 | 2360 | 2360 |

These reads initialize the task context through `common/context.h:init_task_context` and `common/task.h` helpers. In the actual layout, offset48 contains usage/flags storage and offset40 the stack pointer; those are different fields from leader/parent. Subsequent pointer guards can prune a chain built from such values. Run9/current task-field constants match the kernel, establishing a correctness correction in the supplied code. The old context compiler sourceb993404db mentions no task_struct, while its explicit perf-event context conversion targets a different BPF program type; this source observation does not replace an installed-code capture. Which corrected paths execute, tail-slot contents, and their share of256.5→580.4ns remain open. No further production change follows from the static comparison.
