# ARMPERF: retained arm64 run 11 versus x86 d295

Receipt-only analysis requested 2026-11-30. No timing, verification, guest, image, compilation, or Spark job is started. Performance source and settings are unchanged.

## Counter ledger (step 1)

`program-counters.tsv` contains all 2,203 per-program phase records, including zero-run and below-100-run records, for all six applications on both architectures. IDs, raw time, raw count, installed length and bytecode length are retained. `sources.tsv` identifies the exact 12 input JSON files and their SHA256. x86 Tetragon uses the explicitly selected same-image repeat, not the slower original rotate segment. `app-totals.tsv` reproduces every published reference number within its 0.1 ns rounding; the included flag follows the existing May 29 parser's >=100 runs per phase. A zero count has no per-call estimate.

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

Tracee native raw-exit (ID209) alone takes 39.96% of native time at 562.35 ns, versus baseline ID21 at575.60 ns (29.65% baseline time); the identification follows the earlier size-audit identity and relative entry/exit layout and remains to be bound to retained full-symbol/load evidence. The other raw program IDs18/203 is177.52/142.88 ns. OTel's baseline is already about10.8 times faster on arm64 than x86: the between-ISA speedup comparison cannot be interpreted as identical dynamic work or identical host conditions. Tetragon is not generally worse on arm64: its selected aggregate1.389x exceeds x86's1.299x.

## Installed-code evidence boundary

The copied run11 directory has87files (JSON and logs), no installed instruction dump, optimized cache blob, proof or link plan. The coordinator-provided staged P objects exist at `/var/tmp/kprog-tmp/coord-arm-natives/root.run11-20261129/artifacts/user/native-bpf/arm64`. They are **pre-load P**, not installed native code. Earlier `code-size-parts-20261129/REPORT.md` independently records the same ARM instruction-evidence gap in its older captures. A coordination request asks for existing Spark-side run11 installed/cached evidence; no new run is requested. Source-level candidates below must not be presented as measured installed instructions or a quantified runtime cause.

Next: analyze the retained P and source contracts for the ranked programs, including historical Tetragon CO-RE, common ARM entry preservation, helper/map binding and atomic lowering; report design violations separately from ordinary ISA/codegen differences.
