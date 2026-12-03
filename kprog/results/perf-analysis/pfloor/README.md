# Cilium reference-floor metric provenance (2026-12-03)

The **1.319x Cilium floor is stats-off throughput from the November 10 reproduction of the May image**. The May 29 stats-on per-invocation reference is **1.863x**. The existing `pxcilium` receipt uses these metrics correctly. This audit corrects the contradictory Cilium entry in `kprog/docs/todo.md`, the November 21 table header and Cilium comparison, and the same labels and comparison in the November 28 table. Every existing table value is retained.

## Cilium raw sources

All run directories below are under `corpus/results/`. Each has `metadata.json`, which records the statistics mode, and `details/apps/cilium__agent.json`, which contains the workloads and per-program BPF counters. The four runs select `cilium_endpoint_pktgen`, with three samples of 180 seconds in each phase.

| Run after `x86_kvm_corpus_` | `bpf_stats` | Metric | Ratio |
|---|---|---|---:|
| [20261110_142831_693343](../../../../corpus/results/x86_kvm_corpus_20261110_142831_693343/details/apps/cilium__agent.json) | false | Stats-off throughput | 1.318584311x |
| [20260529_033517_489159](../../../../corpus/results/x86_kvm_corpus_20260529_033517_489159/details/apps/cilium__agent.json) | true | Per invocation | 1.863055274x |
| [20261129_112052_090828](../../../../corpus/results/x86_kvm_corpus_20261129_112052_090828/details/apps/cilium__agent.json) | false | Stats-off throughput | 1.289348462x |
| [20261129_140110_450623](../../../../corpus/results/x86_kvm_corpus_20261129_140110_450623/details/apps/cilium__agent.json) | true | Per invocation | 1.297049646x |

For `20261110_142831_693343`, the eBPF packet/s samples are `1222638, 1217640, 1189294`, and the native samples are `1605561, 1589210, 1686864`. Their medians give `1605561 / 1217640 = 1.318584311x`, rounded to **1.319x**. Its [metadata](../../../../corpus/results/x86_kvm_corpus_20261110_142831_693343/metadata.json) has `bpf_stats=false`; all `run_cnt_delta` and `run_time_ns_delta` counters are zero in both phases (62 eBPF records, 53 native records). The throughput calculation uses workload samples.

For the frozen d295 stats-off run `20261129_112052_090828`, eBPF packet/s samples are `1198503, 1200237, 1195417`, and native samples are `1552556, 1545288, 1520555`. Thus `1545288 / 1198503 = 1.289348462x` (**1.289x**), compared with the **1.319x stats-off throughput floor**.

Per-invocation calculations use the May parser's `sum(run_time_ns_delta) / sum(run_cnt_delta)`, retaining records with `run_cnt_delta >= 100`. The ratio is eBPF ns/invocation divided by native ns/invocation:

| Run | Phase | Retained/total programs | Invocations | Nanoseconds | ns/invocation |
|---|---|---:|---:|---:|---:|
| `20260529_033517_489159` | baseline | 2/53 | 842066898 | 411497729902 | 488.675818 |
| `20260529_033517_489159` | post_rejit | 2/53 | 1895968330 | 497308849096 | 262.298078 |
| `20261129_140110_450623` | baseline | 2/53 | 678237321 | 485552053960 | 715.902884 |
| `20261129_140110_450623` | post_rejit | 2/62 | 775196704 | 427867628377 | 551.947172 |

**1.297x per invocation** from `20261129_140110_450623` compares with **1.863x per invocation** from `20260529_033517_489159`. These retain their own runs and match the [pxcilium receipt](../pxcilium/README.md). The November 21 Cilium figures remain 1.108x per invocation and 1.026x stats-off throughput; the November 28 figures remain 1.234x and 1.032x respectively.

## All six entries in the reference column

The source table is [the November 10 six-application receipt](../../kprog_perf_attribution_20261108/README.md#all-six-applications-on-the-rebuilt-2026-05-29-image). The following raw application files reproduce every entry in the column formerly titled `05-29 per call` in [the November 21 table](../../restore-529-20261121/x86-rotate-20261121.md), also used in [the November 28 table](../../x86-rotate-20261128/README.md). Each run's metadata records `bpf_stats=false`, three samples and 180-second workloads. All BPF delta counters in these six runs are zero.

| Application | November 10 run after `x86_kvm_corpus_` | eBPF workload median | Native workload median | Stats-off throughput |
|---|---|---:|---:|---:|
| OTel | [20261110_041432_200000](../../../../corpus/results/x86_kvm_corpus_20261110_041432_200000/details/apps/otelcol-ebpf-profiler__profiling.json) | 41280765.559122 | 76330196.644588 | 1.849x |
| BCC | [20261110_050934_687855](../../../../corpus/results/x86_kvm_corpus_20261110_050934_687855/details/apps/bcc__set.json) | 654620.840000 | 645076.310000 | 0.985x |
| Cilium | [20261110_142831_693343](../../../../corpus/results/x86_kvm_corpus_20261110_142831_693343/details/apps/cilium__agent.json) | 1217640.000000 | 1605561.000000 | 1.319x |
| Tetragon | [20261110_092457_736627](../../../../corpus/results/x86_kvm_corpus_20261110_092457_736627/details/apps/tetragon__observer.json) | 166730.620000 | 168155.780000 | 1.009x |
| Tracee | [20261110_073051_915971](../../../../corpus/results/x86_kvm_corpus_20261110_073051_915971/details/apps/tracee__monitor.json) | 380536.030000 | 360711.990000 | 0.948x |
| Katran | [20261110_101903_560647](../../../../corpus/results/x86_kvm_corpus_20261110_101903_560647/details/apps/katran.json) | 2869143.000000 | 3194718.000000 | 1.113x |

These are workload medians in the units parsed for each application by `phase_samples`; Cilium and Katran use packet/s. For comparison, the original May stats-on counters produce the following per-invocation values:

| Application | May stats-on run after `x86_kvm_corpus_` | eBPF ns/invocation | Native ns/invocation | Per-invocation ratio |
|---|---|---:|---:|---:|
| OTel | [20260529_021623_817446](../../../../corpus/results/x86_kvm_corpus_20260529_021623_817446/details/apps/otelcol-ebpf-profiler__profiling.json) | 3210.399350 | 216.749472 | 14.812x |
| BCC | [20260529_005704_033715](../../../../corpus/results/x86_kvm_corpus_20260529_005704_033715/details/apps/bcc__set.json) | 103.583403 | 102.534035 | 1.010x |
| Cilium | [20260529_033517_489159](../../../../corpus/results/x86_kvm_corpus_20260529_033517_489159/details/apps/cilium__agent.json) | 488.675818 | 262.298078 | 1.863x |
| Tetragon | [20260529_045551_393389](../../../../corpus/results/x86_kvm_corpus_20260529_045551_393389/details/apps/tetragon__observer.json) | 695.191611 | 311.793609 | 2.230x |
| Tracee | [20260529_073309_993570](../../../../corpus/results/x86_kvm_corpus_20260529_073309_993570/details/apps/tracee__monitor.json) | 324.545849 | 330.944994 | 0.981x |
| Katran | [20260529_061439_040837](../../../../corpus/results/x86_kvm_corpus_20260529_061439_040837/details/apps/katran.json) | 178.312736 | 142.397047 | 1.252x |

## Reproduction and completion

The calculations call the existing `load_app`, `phase_samples` and `bpf_aggregate` functions in `kprog/docs/archive/native_eval_20260529.py`. The existing CLI wrapper `kprog/results/flag-tuning-20261117/may29_ratio.py` reproduces throughput with `off=corpus/results/<run>` and per-invocation values with `on=corpus/results/<run>`. All computations read retained files. The previously untracked `metadata.json` and `details/apps/cilium__agent.json` for both November 29 Cilium runs are committed byte-for-byte with this receipt, giving committed source files for the current comparison. The extraction script, full counters, sample vectors and file SHA256 values are retained under `/workspaces/kprog-raw/pfloor/{audit.py,audit.log,evidence.json}`.

| Application | New generations before -> after | New verifier loads before -> after |
|---|---:|---:|
| OTel | 0 -> 0 | 0 -> 0 |
| BCC | 0 -> 0 | 0 -> 0 |
| Cilium | 0 -> 0 | 0 -> 0 |
| Tetragon | 0 -> 0 | 0 -> 0 |
| Tracee | 0 -> 0 | 0 -> 0 |
| Katran | 0 -> 0 | 0 -> 0 |

Existing verification verdicts and application counts are unchanged. This records-only step started zero guests, builds or timing runs. Production changes: 0 lines. The paper is unchanged. Validation checks each displayed ratio against retained raw JSON, each local Markdown link, preservation of the original table values, and `git diff --check`.

The named step is complete. No next step or background PID remains for `pfloor`; subsequent Cilium performance work starts from `kprog/results/perf-analysis/pxcilium/README.md` and the run paths above, under the existing performance freeze. Blockers: none.
