# Cilium x86: frozen-run offline analysis

The frozen d295 Cilium result is **1.297x per invocation** and **1.289x
stats-off throughput**. The 1.319x floor is a stats-off throughput result
from November 10; the May stats-on per-invocation reference is 1.863x.
The existing objects locate additional trace-notification work in the
native entry compared with the May build. A same-image code capture also
locates generic native tail dispatch where the eBPF JIT uses direct jumps.
The retained material establishes these code differences; it provides no
instruction-level allocation of the full measured time difference.

This receipt reads saved counters, ELF objects, source revisions, loader
logs and a previously captured guest snapshot. Production source and
reported numbers stay unchanged. Analysis HEAD was
`702e2886de383b1068b2e29d31bf9af893df08f9`.

## Runs and metrics

Each row below retains its own run. Per invocation uses the May parser's
aggregate nanoseconds divided by aggregate invocations, considering
programs with at least 100 invocations. Throughput uses the ratio of the
two sample medians. Source: each run's `details/apps/cilium__agent.json`
under `corpus/results/`; parser:
`kprog/docs/archive/native_eval_20260529.py`, loaded by
`tools/perf-track/perf_track.py`.

| Run suffix after `x86_kvm_corpus_` | Stats | eBPF ns/invocation | Native ns/invocation | Per-invocation ratio | Stats-off throughput ratio |
|---|---|---:|---:|---:|---:|
| `20260529_033517_489159` | on | 488.675818 | 262.298078 | 1.863 | |
| `20261110_142831_693343` | off | | | | 1.319 |
| `20261129_112052_090828` | off | | | | 1.289 |
| `20261129_140110_450623` | on | 715.902884 | 551.947172 | 1.297 | |

The low-version image is
`sha256:d295375384910f503169365c437ed045f2bd2dd7503d681090b233ff304b4c30`,
built from `28feb136382d5b97af858b1d2269099839d4034f`.
Its build and payload receipt is
`kprog/results/core-header-route-20261128/image-x86-map-identity-20261129-controller.json`.
Its timing entry and run mapping are retained in
`kprog/results/x86-rotate-20261129-d295/{chain.sh,summary.tsv}`.
All four application files select `cilium_endpoint_pktgen`, with saved
workload path `bidirectional-endpoint-to-endpoint` in both phases.

## Hot programs and their objects

The two counted entries in each stats-on phase are `cil_from_contai`,
type `sched_cls`. The native manifest maps that name to
`bpf_lxc.native.o`, symbol `cil_from_container`, source-map prefix
`cilium_calls_0`.

| Run | Phase | Program ID | Invocations | Nanoseconds | Installed code bytes |
|---|---|---:|---:|---:|---:|
| May stats-on | eBPF | 152 | 421029694 | 204595457442 | 1089 |
| May stats-on | eBPF | 173 | 421037204 | 206902272460 | 1089 |
| May stats-on | native | 425 | 944366682 | 248856443360 | 1709 |
| May stats-on | native | 465 | 951601648 | 248452405736 | 1709 |
| d295 stats-on | eBPF | 159 | 339111826 | 242445971970 | 1093 |
| d295 stats-on | eBPF | 164 | 339125495 | 243106081990 | 1093 |
| d295 stats-on | native | 427 | 387571026 | 214278575473 | 842 |
| d295 stats-on | native | 453 | 387625678 | 213589052904 | 842 |

The May active/total counts are eBPF 2/53, native 2/53. The d295 counts are
eBPF 2/53, native 2/62. Counts and ratios remain the recorded values.
The d295 native loader log identifies both hot replacements at lines
1653-1656 and 1752-1755, with original tag `5aab4cb104333426`, native tag
`acce632fa2867084`, and installed native length 842. Its two measurement
boundary requests are at guest uptime 1027.132803 and 1568.232398.
The log records 135 native replacement events and zero terminal
`native-loader failed` events; replacement events count repeated loads.

## Code and configuration differences from May

The retained reference is
`/workspaces/kprog-raw/paper-tree-untracked/vendor/build/native-bpf/x86/stage/cilium/bpf_lxc.native.o`.
Its file SHA256 is
`6cf578f21604862ffdd7e90ea97fe6071acbb62266d891ba53db710a0c049856`.
The current staged object is
`vendor/build/native-bpf/x86/stage/cilium/bpf_lxc.native.o`, SHA256
`41586e9e6baa0a38ed622345e9adc218b25bf244a371858b36d3c7012a563de0`.
The d295 producer manifest names whole-file SHA256
`1178750c38d0ae609fa3b6dd56840c76ef379462bb1963f9f8bb3f855edb3e96`.
`kprog/results/x86-verify-20261201/head-image/image-vs-head.json`
records equal executable sections for all 112 current objects against
d295; the whole-file change includes rebuilt BTF/CO-RE metadata.
The earlier full-file manifest is in
`kprog/results/x86-verify-20261201/d295-p-hash-check.json`.

The unlinked `cil_from_container` symbol grows from 1268 to 1843 bytes;
its containing object's executable sections total 81225 and 71922 bytes.
These are object sizes, separate from installed root and tail sizes.
`bpf_lxc.c` and `lib/trace.h` have identical source bytes at the May
performance-path revision `82ec89cb4` and d295 source revision `28feb1363`.
The source-input differences include the following:

- `vendor/bpf/Makefile` at `82ec89cb4` selects
  `CILIUM_MAX_LXC_OPTIONS`: `MONITOR_AGGREGATION=3`,
  `CT_REPORT_FLAGS=0x0002`, host firewall, DSR and the broader node options.
  At `28feb1363`, lines 92-96 and 221 select the agent's option set:
  `MONITOR_AGGREGATION=0`, `CT_REPORT_FLAGS=0x0007`, policy audit/verdict
  notification, IPv4 masquerade, nodeport and routing. Commit
  `6cdde0600154250e6573adadc3211f3313f2e08c` introduced this selection.
- `bpf_lxc.c:1816` calls `send_trace_notify(TRACE_FROM_LXC, ...)` before
  protocol dispatch. `lib/trace.h:181-205` makes aggregation level 3
  return false for this observation point; level 0 proceeds to construct
  the trace message and `ctx_event_output`. The captured agent header
  `/workspaces/kprog-raw/perf/20261113-cilium-live-config/baseline-state/state/2325/ep_config.h`
  explicitly has `#undef MONITOR_AGGREGATION` and `#define TRACE_NOTIFY 1`.
- In the current unlinked entry the 56-byte trace message construction
  reaches `bpf_perf_event_output` at symbol offset `0x3a8`, relocation
  `0x3a9`, through map `cilium_events`. The retained May entry has no
  `cilium_events` relocation. Thus the May entry omits this particular
  trace output while the low-version entry includes it.
- Other changed P inputs include named helper relocations, the common
  CO-RE producer, the TC control-buffer layout, and the common
  `-x86-cmov-converter-force-all` flag. Their history and object comparison
  are retained in `kprog/results/changes-since-0529/README.md` and its
  `functions.tsv`; this receipt attributes no cycle count to each input.

The trace-work difference is located in code and configuration. The
available records provide no separate measured cost for that operation
or its contribution to the full 262.298078 to 551.947172 ns change.

## Installed code: same-image capture and LTO opportunity

An existing functional snapshot from the same d295 image is retained at
`kprog/results/core-header-route-20261128/x86-check-map-identity-20261129/observations/x86_kvm_corpus_20261129_101051_553482/post_rejit-start/`.
This is a different run from the timed cases above. Its original root
265 is 1093 bytes/268 static x86 instructions; native root 268 is
842 bytes/194 instructions. Both lengths match the corresponding timed
log entries. The snapshot's `kallsyms.txt` resolves the following targets:

| Root | Offset | Saved instruction/target |
|---|---|---|
| original 265 | `0x1d7` | direct call `bpf_skb_event_output` |
| native 268 | `0x123` | direct call `bpf_skb_event_output` |
| original 265 | `0x2c4` | IPv4 direct tail jump to `0xffffffffc0623414` |
| native 268 | `0x1ef` | `cmp %edx,0x44(%rsi)`, program-array maximum |
| native 268 | `0x20c` | slot load `mov 0x130(%rsi,%rdx,8),%rcx` |
| native 268 | `0x22e` | load target entry `mov 0x48(%rcx),%rcx` |
| native 268 | `0x239` | indirect tail jump `jmp *%rcx` |
| native 268 | `0x2e8` | second program-array maximum comparison, drop slot 1 |

The normal native dispatch uses slot 7 for IPv4 or slot 6 for ARP; the
drop path uses slot 1. The captured endpoint program arrays have
`max_entries=50`. A concrete LTO candidate is to specialize these
immutable map shapes and proven index values, folding the two maximum
comparisons and their conditional branches. Mutable slot contents,
null-target behavior, tail-call depth and map-update semantics remain
part of the program. The static code also identifies native indirect
tail dispatch versus the stock JIT's direct tail jump as work for a
future linker investigation. A direct-target optimization would have to
retain program-array update behavior; the current evidence supplies no
speedup estimate for either candidate.

This follows `kprog/docs/design.md:135`: LTO binds map addresses, helpers
and relocations, inlines map/helper operations and preserves semantics.
The trace output is observable program work; preserving the agent's
notification semantics is part of that optimization problem.

## Retained evidence and remaining material

The timed d295 directory keeps counters and shim logs, including source
hashes, IDs, lengths and kernel entry addresses. Its saved files contain
no final native instruction dump, link-cache inputs or per-packet tail
path trace. The May stats-on directory keeps counters and workload
records, with no `details/shim-logs/` directory. The retained May object
is the existing build reference, with no timed-run object digest.
The separate d295 functional snapshot supplies final instructions,
link-cache records and partial map contents for its own run. It cannot
supply the missing timed-run map contents or attribute the timing gap to
a particular tail target or helper.

The next offline step, if another retained timed-code capture is located,
is to join its hot-root bytes, tail targets and link inputs by recorded
IDs/addresses. A subsequent authorized optimization task can work on
the bounded map-shape LTO candidate. Exact cycle attribution needs
material beyond what these timed runs retained.

Raw analysis scripts, disassembly and extracted values are in
`/workspaces/kprog-raw/pxcilium/`: `run-evidence.json`, `run-evidence.log`,
`static-counts.log`, `source-inputs.log`, `*-cil_from_container.dis` and
`installed-*-wide.dis`. Static disassembly uses
`llvm-objdump-18 -dr --disassemble-symbols=cil_from_container` for objects
and `objdump -D -b binary -m i386:x86-64 --insn-width=16 --adjust-vma=...`
for saved installed bytes. No benchmark, guest, rebuild or new verifier
load was run. Cilium generation/load counts before and after this task
are unchanged; other applications were untouched.
