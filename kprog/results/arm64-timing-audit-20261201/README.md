# arm64 timing data, runs 5 to 15: one list of checks applied to every app and every run

Operator 2026-12-01 17:4xZ: "不允许随便作废数据? 你有么有随便作废任何数据? 我们性能差的你是不是一直都不审查, 只审查我们比别人性能好的?"

Every run and every number below stays in the record. A finding is a condition written next to the numbers it concerns, with the direction it pushes the native/eBPF ratio. Nothing is marked unusable and nothing is dropped. The same four checks were applied to each of the six applications in each run, to results that favour kprog and to results that do not.

Sources: dashboard `runs.tsv` (arm64 rows), the run directories `arm64-spark-run5..11-*`, `arm64-run8-9-regressions-20261129`, `arm64-run10-11-regressions-20261129`, `arm64-perf-analysis-20261130` (receipts, findings.tsv, static-P-metrics.tsv, bcc-cause-followup.md, run13-audit-*), the raw trees `/workspaces/kprog-raw/arm64-spark-run5..14`, and the hourly reports 2026-11-30 and 2026-12-01. `collect.py` reads the raw trees with the 05-29 evaluator (`kprog/docs/archive/native_eval_20260529.py`) and wrote `collect.tsv` (every run/app/stats row, per-sample throughput ratios); `tables.py` renders the tables below from `collect.tsv` and `runs.tsv`. Both are read-only.

Reading the tables: per call = eBPF ns / native ns (above 1 means native is faster); throughput = native / eBPF (above 1 means native is faster). Runs: 5 (11-23), 6 (11-23/24), 7 (11-24), 8 (11-26), 9 to 11 (11-29), 13 (11-30/12-01, stopped at 04:47Z 12-01), 14 (12-01, stopped 04:16Z). Run 12 started 2026-11-30 ~23:25Z (hourly report) and its timing containers were deleted; no result of it is retained. Run 15 started 2026-12-01 17:23Z on spark-d5fe and was stopped at 17:31Z (hourly 17:30Z); it has no result. Run 7 has no OTel or Tracee row in runs.tsv, run 10 has no Tetragon row (panic, recorded in the run 11 README), run 13 and 14 hold stats-off windows for OTel, BCC, Tetragon, Tracee, Katran (13) and OTel, BCC (14) plus the stats-on windows listed.

## Numbers


Per call, stats on: ratio eBPF ns / native ns (eBPF ns / native ns)

| App | run 5 | run 6 | run 7 | run 8 | run 9 | run 10 | run 11 | run 13 | run 14 |
|---|---|---|---|---|---|---|---|---|---|
| OTel | 1.004 (253.1 / 252.1) | 1.017 (261.8 / 257.5) | - | 1.055 (253.6 / 240.4) | 1.044 (291.3 / 278.9) | 1.054 (293.0 / 277.9) | 1.006 (292.3 / 290.5) | 1.025 (249.9 / 243.7) | - |
| BCC | 0.952 (93.3 / 98.0) | 0.938 (93.0 / 99.2) | 0.956 (93.2 / 97.5) | 0.971 (94.6 / 97.5) | 0.905 (95.2 / 105.2) | 0.959 (95.4 / 99.4) | 0.917 (94.5 / 103.1) | 0.929 (95.6 / 102.8) | - |
| Cilium | 1.015 (1000.6 / 985.7) | 1.017 (995.3 / 978.7) | 1.035 (1012.3 / 978.2) | 1.020 (988.4 / 969.4) | 0.822 (1081.3 / 1314.7) | 0.970 (1044.0 / 1076.2) | 0.958 (1036.8 / 1082.1) | error, eBPF 1025.0 ns, no native | - |
| Tetragon | 1.384 (446.0 / 322.2) | 1.384 (446.8 / 322.7) | 1.400 (450.4 / 321.7) | 1.435 (447.8 / 312.1) | 1.444 (425.0 / 294.3) | - | 1.389 (415.7 / 299.3) | - | - |
| Tracee | 1.585 (334.1 / 210.8) | 1.534 (332.9 / 217.0) | - | 1.645 (334.2 / 203.1) | 1.267 (399.7 / 315.6) | 1.582 (421.7 / 266.6) | 1.384 (410.2 / 296.3) | - | - |
| Katran | 0.957 (165.3 / 172.8) | 0.932 (162.8 / 174.6) | 0.954 (164.5 / 172.4) | 0.993 (164.2 / 165.3) | 1.001 (181.1 / 181.0) | 0.975 (184.7 / 189.4) | 0.957 (178.8 / 186.8) | - | - |

Throughput native/eBPF, stats off: median (three samples)

| App | run 5 | run 6 | run 7 | run 8 | run 9 | run 10 | run 11 | run 13 | run 14 |
|---|---|---|---|---|---|---|---|---|---|
| OTel | 1.013 (1.005,1.013,1.008) | 1.016 (1.014,1.027,0.992) | - | 0.999 (1.000,0.992,1.007) | 1.004 (1.015,0.974,1.006) | 1.020 (1.020,1.038,0.993) | 1.015 (1.021,1.015,1.016) | 1.018 (1.021,1.004,1.027) | 1.041 (1.074,1.029,1.016) |
| BCC | 1.011 (1.010,1.097,1.005) | 0.980 (0.979,1.008,0.980) | 1.071 (1.004,1.074,1.059) | 1.021 (1.023,0.979,1.042) | 1.036 (1.033,1.041,1.035) | 1.036 (1.055,1.022,1.034) | 1.037 (1.046,1.004,1.037) | 1.392 (1.345,1.424,1.468) | 1.090 (1.071,1.095,1.182) |
| Cilium | 1.084 (1.084,1.084,1.087) | 1.050 (1.056,1.046,1.053) | 1.124 (1.131,1.142,1.075) | 1.009 (1.009,0.992,1.019) | 1.031 (1.005,1.029,1.056) | 0.919 (0.913,0.903,0.919) | 0.883 (0.889,0.883,0.882) | error | error |
| Tetragon | 1.237 (1.208,1.241,1.232) | 1.222 (1.324,1.200,1.210) | 1.245 (1.164,1.245,1.285) | 1.230 (1.232,1.288,1.189) | 1.359 (1.329,1.519,1.393) | - | 1.427 (1.360,1.427,1.355) | 3.720 (2.932,3.725,3.641) | - |
| Tracee | 1.398 (1.428,1.410,1.369) | 1.404 (1.409,1.370,1.397) | - | 1.512 (1.493,1.538,1.507) | 1.327 (1.448,1.268,1.314) | 1.412 (1.193,1.573,1.336) | 1.558 (1.414,1.650,1.492) | 1.514 (1.507,1.478,1.545) | - |
| Katran | 1.008 (1.009,1.005,1.010) | 0.991 (0.989,0.991,0.993) | 1.001 (0.994,1.011,1.007) | 1.015 (1.016,1.016,1.008) | 1.028 (1.030,1.027,1.028) | 0.999 (0.999,0.990,1.010) | 1.020 (1.020,1.015,1.019) | 1.018 (1.012,1.017,1.018) | - |

Throughput native/eBPF, stats on: median (three samples)

| App | run 5 | run 6 | run 7 | run 8 | run 9 | run 10 | run 11 | run 13 | run 14 |
|---|---|---|---|---|---|---|---|---|---|
| OTel | 0.988 (1.003,0.988,0.971) | 0.990 (0.987,0.989,1.001) | - | 1.001 (1.005,0.995,1.009) | 1.017 (1.035,1.017,1.006) | 0.966 (0.980,0.973,0.949) | 0.997 (1.016,0.997,1.021) | 0.998 (1.002,1.000,0.998) | - |
| BCC | 0.927 (0.943,0.944,0.894) | 0.988 (0.988,0.912,1.034) | 0.940 (0.940,0.897,0.976) | 0.923 (0.926,0.923,0.943) | 0.791 (0.775,0.772,0.800) | 0.877 (0.877,0.909,0.897) | 0.617 (0.631,0.617,0.577) | 0.990 (0.750,0.878,1.555) | - |
| Cilium | 1.061 (1.078,1.061,1.066) | 1.091 (1.078,1.100,1.095) | 1.098 (1.093,1.095,1.121) | 0.958 (0.950,0.982,0.958) | 0.966 (0.995,0.927,0.966) | 0.940 (0.915,0.940,0.927) | 0.949 (0.924,0.981,0.864) | error | - |
| Tetragon | 1.171 (1.199,1.137,1.133) | 1.181 (1.081,1.203,1.106) | 1.130 (1.162,1.130,1.137) | 1.150 (1.142,1.189,1.150) | 1.064 (1.027,1.113,1.064) | - | 0.918 (1.120,0.775,0.918) | - | - |
| Tracee | 1.283 (1.221,1.306,1.292) | 1.233 (1.250,1.209,1.226) | - | 1.255 (1.255,1.286,1.232) | 1.163 (1.220,1.117,1.163) | 1.094 (1.092,1.094,1.111) | 0.999 (0.973,1.088,0.999) | - | - |
| Katran | 0.991 (0.994,0.968,1.002) | 0.823 (0.823,0.914,0.810) | 0.923 (1.182,0.923,0.903) | 1.259 (1.251,1.273,1.242) | 1.682 (1.699,1.832,1.640) | 1.076 (0.440,1.416,1.335) | 2.174 (1.293,2.174,0.977) | - | - |

Spread across runs (runs with a per-call number; run 13 included where it has one)

| App | per-call n | mean | sd | min | max | thr-off n | mean | sd | min | max |
|---|---|---|---|---|---|---|---|---|---|---|
| OTel | 7 | 1.029 | 0.022 | 1.004 | 1.055 | 8 | 1.016 | 0.012 | 0.999 | 1.041 |
| BCC | 8 | 0.941 | 0.023 | 0.905 | 0.971 | 9 | 1.075 | 0.123 | 0.980 | 1.392 |
| Cilium | 7 | 0.977 | 0.074 | 0.822 | 1.035 | 7 | 1.014 | 0.086 | 0.883 | 1.124 |
| Tetragon | 6 | 1.406 | 0.027 | 1.384 | 1.444 | 7 | 1.634 | 0.923 | 1.222 | 3.720 |
| Tracee | 6 | 1.500 | 0.144 | 1.267 | 1.645 | 7 | 1.446 | 0.083 | 1.327 | 1.558 |
| Katran | 7 | 0.967 | 0.024 | 0.932 | 1.001 | 8 | 1.010 | 0.012 | 0.991 | 1.028 |

DeepSeek paused (runs 5-8) vs serving (runs 9-11): mean eBPF ns, native ns, ratio per app

| App | paused: eBPF / native / ratio | serving: eBPF / native / ratio |
|---|---|---|
| OTel | 256.2 / 250.0 / 1.025 (n=3) | 292.2 / 282.4 / 1.035 (n=3) |
| BCC | 93.5 / 98.0 / 0.954 (n=4) | 95.0 / 102.6 / 0.927 (n=3) |
| Cilium | 999.1 / 978.0 / 1.022 (n=4) | 1054.0 / 1157.7 / 0.910 (n=3) |
| Tetragon | 447.8 / 319.7 / 1.401 (n=4) | 420.4 / 296.8 / 1.416 (n=2) |
| Tracee | 333.7 / 210.3 / 1.587 (n=3) | 410.5 / 292.8 / 1.402 (n=3) |
| Katran | 164.2 / 171.3 / 0.959 (n=4) | 181.5 / 185.7 / 0.977 (n=3) |

## Conditions per run (check c)

| Run | Date | Runtime image / root | Kernel Image | Guest | DeepSeek on the same Spark | Placement |
|---|---|---|---|---|---|---|
| 5 | 11-23 08:12-10:44Z | code dcf4a1aef | 4888c1c4 | 4 vCPU / 8 GiB | paused 08:12-10:56Z | CPUs 15-19, two Sparks |
| 6 | 11-23 19:43Z - 11-24 | same procedure | not stated in the README | 4 vCPU / 8 GiB | paused 11-23 19:40Z - 11-24 03:3xZ | same |
| 7 | 11-24 03:44-05:24Z | same procedure | not stated | not stated | paused 03:44-05:2xZ | same |
| 8 | 11-26 15:34-18:06Z | 7a11cb60285a | eb774da0 | 4 vCPU | paused 15:23-18:1xZ | same |
| 9 | 11-29 01:19-03:58Z | 43f4b317480f | eb774da0 | 4 vCPU | serving on both | same |
| 10 | 11-29 07:18-09:48Z | f4324f7fb6b4 | eb774da0 | 4 vCPU | serving | same |
| 11 | 11-29 10:18-12:57Z | 83f826c39859 | eb774da0 | 4 vCPU | serving | same |
| 13 | 11-30 20:31Z - 12-01 04:47Z | 67ca19e0c308 (P of runs 9-11) | 0977c4b2 | 8 GiB | serving (hourly 11-30 20:3xZ and the 12-01 04:16Z decision: the DeepSeek head is on spark-9773) | same |
| 14 | 12-01 01:00-04:16Z | e91d57c92f0b (LSE, C1, C4) | 0977c4b2 | 8 GiB | serving; from 03:33Z the DeepSeek head failed to start beside the guest; the coordinator stopped run 14 at 04:16Z | same |

C1, DeepSeek. Runs 5-8 ran with DeepSeek paused, runs 9-13 with it serving. Mean per-call ns of the stats-on arm, paused (runs 5-8) against serving (runs 9-11), is in the last table of Numbers: the eBPF arm is higher under serving for OTel (256.2 to 292.2 ns), Tracee (333.7 to 410.5), Katran (164.2 to 181.5) and Cilium (999.1 to 1054.0), about equal for BCC (93.5 to 95.0), and lower for Tetragon (447.8 to 420.4). Run 8 (paused) and run 9 (serving) have the same kernel Image eb774da0, so the kernel does not explain the step; the runtime image and the native path also changed between them, so serving is one of several coincident changes. Direction: a slower eBPF arm raises the ratio when the native arm does not slow equally; the native arms of Tracee (210.3 to 292.8) and Cilium (978.0 to 1157.7) slowed more, so their ratios fell (favours eBPF), OTel's ratio rose slightly (1.025 to 1.035, favours native). The retained data do not separate serving from the code change.

C2, runs 13 and 14. Run 13's BCC stats-off window has the largest throughput ratio of any BCC window, 1.392 (others 0.980-1.090). Its baseline sockfd rate is 140k ops/s against 245k in run 11 and the post rate is 303k (bcc-cause-followup.md); all 23 replacements finished 196 s before measurement. The low baseline pushes the ratio up (favours native). The dashboard marks the Tetragon run 13 row (287 baseline against 85 post programs) and leaves the BCC row unmarked; both stay in the table with their numbers. Run 14's BCC stats-off 1.090 (1.071, 1.095, 1.182) is the second elevated BCC window; it ran while DeepSeek was restarting on the same Spark and is likewise unmarked. Its direction is toward native.

C3, placement. All runs use `spark-rotate.sh` on CPUs 15-19 (Cortex-X925 cluster); spark-9773 runs OTel, BCC, Cilium and spark-d5fe runs Tetragon, Tracee, Katran. No app was timed on both Sparks, so a difference between Sparks is confounded with the app.

C4, stats on and off. Per-call numbers exist only in the stats-on windows; throughput exists in both. BCC's stats-on throughput is below 1 in 8 of 8 windows (0.617-0.990; run 13's 0.990 has samples 0.750, 0.878, 1.555), toward eBPF. Katran's stats-on throughput samples range from 0.440 to 2.174, in both directions. Stats-on throughput is noisier than stats-off throughput for every app.

## Check (a): same work per call, one list for every app

| App | Finding | Runs | Direction |
|---|---|---|---|
| Tracee | native read task_struct at offsets the eBPF program does not use: one P (sha 7c0ebcb0853f) with no access at 2320/2272/2256/2360; runs 9-11 (eebbca680337) use them 869/482/498/1558 times (defects.tsv, arm64-spark-run9) | 5, 6, 8 | favours native; per call 1.585, 1.534, 1.645 against 1.267, 1.582, 1.384 in runs 9-11; run 10, with the offsets used, lies inside the run 5-8 range |
| Tetragon | 42 sites in 42 objects read task_struct___local.thread_pid at 96 (the flavor layout) where the kernel has 2360 (tetragon-thread-pid-offsets.tsv, object hashes and instruction words per run) | 5, 6-7, 8 | not determinable from receipts: same-width load at another address feeding a filter; per call 1.384, 1.384, 1.400, 1.435 against 1.444, 1.389 with the offset corrected, no visible shift |
| All six | until d9dc8863f5 (2026-11-28 18:06Z, "one generated CO-RE header compiler entry for all native producers") the producer answered CO-RE queries for flavor types from the app's own vmlinux.h (core-answers.py docstring: a BCC biosnoop read at request+8 where the kernel has +96). Runs 9-11 use the single BTF-answer route | 5-8 | unknown for BCC, Cilium, Katran, OTel: the P objects of runs 5-11 for these four apps are not retained (arm64-spark-objects-20261129 holds only tracee and tetragon; /var/tmp/kprog-tmp was lost at 13:36Z). The target-BTF offset check was not done for them. Cilium and Katran hot programs read no task_struct fields; BCC hot bodies (sys_enter/exit, sched_switch) use helpers and map operations |
| Tracee | map identity cleared at every ARM branch target (efda1c107 main.rs 2185-2191; the rule dates from 847d1028d, 11-22): the PID-filter inner lookup stays generic in trace_sys_exit; raw_exit native 256.5 ns (run 8) to 580.4 ns (run 9) | 5-11 | favours eBPF; installed code is absent, so the share is not measured |
| Cilium | named lookups in local callee functions not bound (H1; fixed in d573e0f07 and 976e15e94 before run 10); run 9 native cil_from_container 1314.7 ns at 952 B against 969.4 ns at 2464 B in run 8 | 5-9 | favours eBPF; run 9 per call 0.822 |
| BCC | handle_switch named lookup in the local body (H1) | up to 9 | favours eBPF; sched_switch native 104.9 to 141.0 ns (run 8 to 9) |
| BCC, Cilium | acquire/release exclusive pairs (ldaxr/stlxr) at counter updates where the JIT emits a relaxed STADD; BCC sys_exit costs 17.4 ns more per call (76.1 to 93.5) and carries 7.6 ns of the 8.55 ns per-call gap (89% of it with sys_enter 0.31); Cilium has four such updates on the established-flow path | 9-11 receipts; code of 5-8 not retained | favours eBPF; BCC per call below 1 in 8 of 8 windows |
| All apps | fixed five-STP entry frame in native entries, helper calls as constant + BLR instead of BL; bounded in below1-run11 at about 0.3 ns BCC, 4 ns Cilium, 2.5 ns Katran | 5-11 | favours eBPF, small |
| All apps | native inlines current-task and CPU reads and array lookups, hash lookups call `__htab_map_lookup_elem` directly | 9-11 | favours native, small and unmeasured |
| Katran | no atomic, no layer above 2.5 ns; 5-6 ns of the 7.97 ns of run 11 unattributed | 5-11 | none identified; ratio 0.932-1.001 inside its spread |
| OTel | one counted program (native_tracer_entry); no arm64-only semantic difference established | 5-11 | none identified |

Limit of the check: BCC, Cilium, Katran and OTel were checked from receipts (run 11 counters, static P metrics, source rules); no object of theirs from runs 5-8 exists. Their P in runs 9-11 is one file set (run 13 receipts: P as in runs 9-11). The first retained evidence for runs 5-8 is the installed lengths in the run 8-9 report.

## Check (b): measured program sets, eBPF arm against native arm

Counted programs / recorded programs, stats on: eBPF arm vs native arm

| App | run 5 | run 6 | run 7 | run 8 | run 9 | run 10 | run 11 | run 13 | run 14 |
|---|---|---|---|---|---|---|---|---|---|
| OTel | 1/12 vs 1/12 | 1/12 vs 1/12 | - | 1/12 vs 1/12 | 1/12 vs 2/12 | 1/12 vs 1/12 | 2/12 vs 1/12 | 1/12 vs 1/12 | - |
| BCC | 12/23 vs 12/23 | 12/23 vs 12/23 | 12/23 vs 13/23 | 13/23 vs 12/23 | 12/23 vs 12/23 | 12/23 vs 12/23 | 12/23 vs 12/23 | 12/23 vs 12/23 | - |
| Cilium | 2/60 vs 2/64 | 2/72 vs 2/54 | 2/60 vs 2/55 | 2/72 vs 2/62 | 2/72 vs 2/57 | 2/72 vs 2/59 | 2/70 vs 2/52 | - | - |
| Tetragon | 23/287 vs 23/287 | 21/287 vs 23/287 | 21/287 vs 23/287 | 21/287 vs 23/287 | 21/287 vs 21/287 | - | 21/287 vs 21/287 | - | - |
| Tracee | 39/167 vs 39/167 | 39/167 vs 39/167 | - | 39/167 vs 39/167 | 39/167 vs 39/167 | 39/167 vs 39/167 | 39/167 vs 39/167 | - | - |
| Katran | 1/1 vs 1/1 | 1/1 vs 1/1 | 1/1 vs 1/1 | 1/1 vs 1/1 | 1/1 vs 1/1 | 1/1 vs 1/1 | 1/1 vs 1/1 | - | - |

B1 Tetragon: native counts 23 programs against 21 for eBPF in runs 6, 7, 8 (equal in runs 5, 9, 11); the two extra native programs enter the native aggregate only. Direction not determinable from the counts.
B2 BCC: 13 against 12 in run 7 (native one more) and 12 against 13 in run 8 (eBPF one more): opposite directions in adjacent runs.
B3 OTel: 1 against 2 in run 9 (native one more), 2 against 1 in run 11 (eBPF one more): opposite directions.
B4 Cilium: the recorded program count differs between the arms by 4 to 18 in every run (native 64 against 60 in run 5; native 52-62 against 60-72 in runs 6-11). The loader's replacement windows (the M1 class of finding, as Tetragon run 13) leave different sets; the two counted programs are cil_from_container instances whose pairing across arms is not established (run 11: eBPF 942.8 / 1129.4 ns, native 1117.5 / 1047.8 ns), so the direction is unknown.
B5 Tracee 39/167 and Katran 1/1 are equal in every window.
B6 Tetragon run 13 stats-off: 287 baseline programs and 85 post programs; 7 replacements started after the first measurement request and 5 after the finish (run13-load-windows.tsv). Throughput 3.720 favours native.
B7 Cilium runs 13 and 14 end in error (lifecycle timeout 1800 s in run 13 stats-off and run 14; endpoint generation timeout in run 13 stats-on). Run 13 stats-on has an eBPF number (1025.0 ns) and no native number. The failure sits on the native/loader side and favours eBPF.

## Check (d): spread across runs

The Spread table above gives mean, sd, min, max of the per-call ratio and of the stats-off throughput over the runs that have one.

D1 BCC per call 0.905-0.971 in 8 of 8 windows (mean 0.941, sd 0.023): below 1 every time, consistent with the atomic finding.
D2 Katran 0.932-1.001 (mean 0.967, sd 0.024): below 1 in 6 of 7 windows, at 1 within one run-to-run sd of the mean.
D3 Cilium 0.822-1.035 (mean 0.977, sd 0.074): per call 1.015-1.035 in runs 5-8, 0.822-0.970 in runs 9-11; stats-off throughput 1.050-1.124 in runs 5-7 and 0.883-0.919 in runs 10-11, the two lowest Cilium throughputs.
D4 OTel 1.004-1.055 (mean 1.029, sd 0.022).
D5 Tetragon per call 1.384-1.444 (sd 0.027); stats-off throughput 1.222-1.427 plus 3.720 (run 13).
D6 Tracee per call 1.267-1.645 (sd 0.144, the widest); the four highest values are runs 8, 5, 10, 6; three of them carry the offset defect, run 10 does not.
D7 Within-window sample spread of stats-off throughput: under 0.1 for most windows (OTel, Katran, Cilium), 0.38 for Tracee run 10 (1.193-1.573), 0.12 for Tetragon run 6, 0.19 for Tetragon run 9, 0.11 for BCC run 14.

## Findings by direction (all numbers stay in the tables)

Favour native: Tracee wrong offsets (runs 5, 6, 8); Tetragon run 13 stats-off incomplete post set (3.720); BCC run 13 stats-off low baseline sockfd rate (1.392) and run 14 (1.090), both unmarked in defects.tsv; OTel ratio under DeepSeek serving (small).
Favour eBPF: BCC atomics (all runs), BCC and Cilium local-callee lookups (up to run 9), Tracee map-identity joins (runs 5-11), Cilium run 9 (0.822), BCC stats-on throughput (8 of 8 below 1), Cilium stats-off throughput 0.919 and 0.883 (runs 10-11), entry frame and BLR calls (small), Cilium runs 13 and 14 native error, Tracee and Cilium native arms slowing more than eBPF under DeepSeek serving.
Direction not determinable: Tetragon offsets (runs 5-8); counted-set differences (OTel, BCC, Tetragon, Cilium); DeepSeek serving against paused as a whole; the offset check for BCC, Cilium, Katran, OTel in runs 5-8 (objects absent).

## What remains

1. Rebuild the P objects of the run 5-8 commits for BCC, Cilium, Katran and OTel and run the target-BTF offset comparison that was done for Tracee and Tetragon.
2. Mark the BCC run 13 and run 14 stats-off windows in defects.tsv next to the Tetragon run 13 row, so anomalies of the same size are treated alike (dashboard edit; this task changes no data file).
3. Pair the two Cilium instances across arms by program tag to read the 2/72 against 2/57 sets.
