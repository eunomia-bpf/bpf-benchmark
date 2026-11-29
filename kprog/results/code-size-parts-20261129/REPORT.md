# Hot-program native and JIT byte breakdown

Coordinator2026-11-29T12:17Z; measurement from retained captures only. Production, images, flags and benchmark settings are unchanged.

Hot means maximum measured post-phase BPF time within each app. x86 uses the same4ac startup pairs as the earlier size census, except the explicitly separate518Tetragon instruction capture. ARM identities and paired lengths are Spark run9 on43f; they are not the partial TCG startup census.

## Installed totals

| Architecture / image | App | Hot native entry | JIT B | Native B | Native/JIT |
|---|---|---|---:|---:|---:|
| x86 / 4ac11a36f634 | otelcol-ebpf-profiler/profiling | native_tracer_entry | 3815 | 3665 | 96.07% |
| x86 / 4ac11a36f634 | bcc/set | sys_enter | 108 | 74 | 68.52% |
| x86 / 4ac11a36f634 | cilium/agent | cil_from_container | 1093 | 842 | 77.04% |
| x86 / 4ac11a36f634 | tracee/monitor | tracepoint__raw_syscalls__sys_exit | 269 | 237 | 88.10% |
| x86 / 4ac11a36f634 | katran | balancer_ingress | 13641 | 10117 | 74.17% |
| x86 / 518695727325 | tetragon/observer | generic_tracepoint_event | 14942 | 13643 | 91.31% |
| arm64 / 43f4b317480f | otelcol-ebpf-profiler__profiling | native_tracer_e (97fe0ea589356d49) | 4112 | 2968 | 72.18% |
| arm64 / 43f4b317480f | bcc__set | sys_enter (b384d88950b7bbb9) | 184 | 224 | 121.74% |
| arm64 / 43f4b317480f | cilium__agent | cil_from_contai (5aab4cb104333426) | 1392 | 952 | 68.39% |
| arm64 / 43f4b317480f | tetragon__observer | generic_tracepo (4462453a4dda1451) | 15960 | 13504 | 84.61% |
| arm64 / 43f4b317480f | tracee__monitor | tracepoint__raw (63696dbb67b3069f) | 352 | 368 | 104.55% |
| arm64 / 43f4b317480f | katran | balancer_ingres (90e1a12c30a4bce5) | 14328 | 9952 | 69.46% |

The half-code target is not met by any selected hot program. These hot-program ratios differ from the74–85% x86 application totals because the totals include cold programs and repeated loaded instances.

## Disjoint x86 parts

Counts reconcile exactly to each installed total. Inline figures count identified source-matched regions, not every possible inlined operation. Unidentified loops/helper lowering stay in Remaining; that column is not asserted to be pure application logic. Stack ops include useful keys and locals as well as spills. Local subprogram rows include their own frames. Tail-call inline regions include cleanup. NOPs include reserved patch slots and are not all alignment or deletable bytes.

| App / capture | Side | Total | Frame/control | Stack ops | Inline identified | Local subprograms | NOP/reserved | Remaining |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| otelcol-ebpf-profiler/profiling / 4ac11a36f634 | native | 3665 | 55 | 429 | 545 | 0 | 5 | 2631 |
| otelcol-ebpf-profiler/profiling / 4ac11a36f634 | jit | 3815 | 48 | 249 | 609 | 0 | 5 | 2904 |
| bcc/set / 4ac11a36f634 | native | 74 | 18 | 19 | 0 | 0 | 8 | 29 |
| bcc/set / 4ac11a36f634 | jit | 108 | 19 | 7 | 0 | 0 | 8 | 74 |
| cilium/agent / 4ac11a36f634 | native | 842 | 49 | 132 | 177 | 0 | 5 | 479 |
| cilium/agent / 4ac11a36f634 | jit | 1093 | 44 | 93 | 123 | 0 | 5 | 828 |
| tracee/monitor / 4ac11a36f634 | native | 237 | 38 | 15 | 102 | 0 | 5 | 77 |
| tracee/monitor / 4ac11a36f634 | jit | 269 | 40 | 15 | 82 | 0 | 5 | 127 |
| katran / 4ac11a36f634 | native | 10117 | 44 | 2265 | 1764 | 272 | 8 | 5764 |
| katran / 4ac11a36f634 | jit | 13641 | 35 | 1810 | 2324 | 776 | 8 | 8688 |
| tetragon/observer / 518695727325 | native | 13643 | 55 | 3448 | 367 | 0 | 5 | 9768 |
| tetragon/observer / 518695727325 | jit | 14942 | 48 | 2225 | 280 | 0 | 5 | 12384 |

| Additional requested part | Native x86 observation | JIT x86 observation |
|---|---|---|
| ELF CO-RE/ABI/IR metadata copied into executable length | 0 B; selected optimized proof read-only payload section is empty; metadata sections are not appended by the kernel link | 0 B; JIT length counts machine code, not BTF/ELF metadata |
| Separate constant/read-only pools | 0 B in these selected x86 proof/link paths; address constants remain counted inside instructions | No separate literal pool in these x86 JIT captures; constants are instruction immediates |
| Hash/LPM map-lookup routine bodies | External kernel/module callees, not copies inside each native program; call/result handling is counted above | External helper bodies are outside JIT length as well |
| memcpy-like operations inside entry bodies | Not separately established; included in Remaining, not assigned zero | Not separately established; included in Remaining |
| Dead executable code after folding | Not proven by this physical accounting | Not inferred from disassembly alone |

## Findings and counterparts

- The native wrapper outside the captured linked body is46/18/46/38/32B for OTel/BCC/Cilium/Tracee/Katran. This includes stock entry, return and applicable tail-counter/callee preservation, not allocation padding. Kernel pack-allocation slack and exception tables are excluded from jited_prog_len.

- Katran has actual local calls to native offsets9832 and10016: jhash184B and jhash_2words88B, together272B. Its original JIT has two subprograms of510B and266B (776B). The same-source call sites in vendor/bpf/katran/katran/lib/bpf/balancer.c:29–34 call these hash functions. This is a shared-operation counterpart, not evidence of a native-only map-lookup copy. Exact source names are absent from the JIT function-address capture, so the source correspondence is not a machine-code equivalence proof.

- Native stack-relative instruction bytes exceed the JIT observations by180B for OTel,1223B for Tetragon and455B for Katran. The native totals still fall. These excess instruction bytes identify compiler/frame traffic to inspect; they do not show that the accessed state or spills are dead.

- Source-level ARM candidate: arch/arm64/net/bpf_jit_comp.c push_callee_regs/pop_callee_regs take the ctx->native branch unconditionally and emit five STP plus five LDP instructions for X19–X28:40B of callee preservation in every native wrapper. The ordinary JIT uses its used-register set unless it is an exception boundary/callback. The native branch also forces fp_used. Native entry stripping in native_link/src/main.rs models only X19–X22; other AAPCS saves remain in P, and selected stripped pairs become four-byte NOPs rather than disappearing. This exposes potential redundant preservation and dead padding in the common ARM path. Which saves are actually redundant depends on native body use, tail cleanup, private stack and ABI obligations; no kernel/loader/linker change is made here. The40B is a source-contract count, not a replacement for missing per-app ARM dumps.

## ARM coverage limit

All six ARM size-census archives retain lengths/logs but no installed JIT/native bytes or cache proofs. Spark run9 raw counter captures do not add instruction dumps. Therefore frame, inline, local routine, pool and padding counts per ARM hot program remain unobserved. The40B native callee-save contract above is a known common subset, not a complete measured partition. Static run9 P is retained only for Tracee/Tetragon and can differ from the installed post-LTO code; it is not used to fill missing numbers.

For an exact ARM table the missing evidence is the installed original/native instruction dump, function address/length list, and selected optimized proof/blob/plan for the paired IDs in inventory.json. No new runtime is started during the image hold.

## Reproduction and evidence

Published inventory.py/decode_x86.py/parts_x86.py read retained files on CPUs16/18. parts-v1-result.json records the actual successful command; parts-v1.json retains every instruction label and helper/local-function range. inventory.json retains original/native ID pairing, all post counters, archive members and raw SHA256. The complete initial table is parts-v1.md. No production rule, selection, tuning or byte trimming was introduced.

## Retained ARM P follow-up

The corrected source audit (arm-source-audit-v2.json/.md) records exact instruction offsets and hashes. Tracee raw-exit P is132B: its two X20/X19 stack-pair sites at offsets4/116 become8B of NOPs under the common strip rule. Tetragon tracepoint P is11116B: four X22/X21 or X20/X19 sites at12/16/10116/10128 predict16B of NOPs. Its X24/X23 pair at8/10132 remains8B of P save/restore instructions, in addition to the wrapper's fixed preservation. These name concrete padding/duplicate-preservation candidates in the common path; they are not installed post-LTO byte counts.

The common decoder's candidate mask also admits some non-pair instructions. The initial audit's retained-pair/mention counts were therefore superseded; its raw output remains. The corrected audit distinguishes architectural pairs and finds no non-pair selected for stripping in either object. It does not establish semantic mis-stripping in these captures.

The wrapper's80B save-area layout is directly consumed by native tail-call lowering: SP is reset to X26-80 and all five register pairs are restored. Thus the40B preservation count cannot be treated as independently removable overhead. ABI, tail transfer and the selected optimized body must be considered together. No production or tuning change is made.

## Identified helper counterparts

The refined parts-v2 table reclassifies the same installed bytes using helper-calls-v2.json. Direct-tail cleanup and current-task/CPU sequences now count in the JIT inline category. All totals still reconcile; parts-v1 remains as the initial lower-bound partition. The stack-traffic comparison changes by7B for OTel/Tetragon because the tail-counter load is now inside its identified helper region, not because code changed.

| App / image | JIT direct tail sites / B | Native indirect tail sites / B | JIT current-task/CPU sites / B | Native current-task/CPU sites / B |
|---|---:|---:|---:|---:|
| otelcol-ebpf-profiler/profiling / 4ac11a36f634 | 1 / 43 | 1 / 89 | 1 / 20 | 1 / 19 |
| bcc/set / 4ac11a36f634 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| cilium/agent / 4ac11a36f634 | 3 / 123 | 2 / 156 | 0 / 0 | 0 / 0 |
| tracee/monitor / 4ac11a36f634 | 0 / 0 | 1 / 74 | 1 / 20 | 1 / 19 |
| katran / 4ac11a36f634 | 0 / 0 | 0 / 0 | 2 / 38 | 2 / 38 |
| tetragon/observer / 518695727325 | 1 / 43 | 1 / 89 | 7 / 140 | 7 / 133 |

Cilium's JIT contains three direct, live-patched tail sites at offsets672/783/1036 for immediate keys7/6/1,41B each. Native code has two78B indirect bodies at493/742; its first body merges the6/7 paths. Each native body reads max_entries, bounds-checks the index, loads the indexed program slot and tests it for null. The JIT direct path uses live kernel poke slots and omits those bounds/slot/null operations. The native key1 path also uses the generic body despite a preceding constant index. This is a concrete common-lowering extra-work candidate, measured as code/mechanism rather than an isolated runtime regression. The physical tail totals are156native versus123JIT bytes; shared site layout prevents treating the33B difference as a per-call saving.

The separate518Tetragon capture has one43B direct JIT tail site for key2 versus one89B native indirect body. OTel also has a43B direct site, in addition to its previously identified66B indirect site; its native code has one89B indirect site. Those static site sets are retained rather than equated as equal dynamic path counts.

Current-task access has an inline counterpart on both sides:19B native versus20B JIT per identified site. Tetragon has7sites(133/140B); OTel and Tracee have1each(19/20B). Katran's two CPU-number sequences occupy38B on each side. These are not native-only duplicated helper bodies. CALL-target matching resolves same-capture helper addresses and retains unresolved targets; absence from CALL matches is not absence of inline work.

Every identified generic native tail body contains three6B conditional branches(18B); the retained generic JIT tails have three2B branches(6B). Tracee's74B native versus62B generic JIT region has exactly that12B conditional-branch-size difference in aggregate; other instruction encodings/layouts remain separately visible. This identifies common emitted-code width overhead without changing branch encoding or trimming bytes. Runtime costs and a safe common repair are not measured here. Production remains unchanged.
