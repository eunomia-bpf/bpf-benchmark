# Pooled timing numbers per code version (2026-12-01)

Operator 2026-12-01 18:4xZ: "我们是不是应该把许多次合并一下?" Every run of the same code version (image + source commit) is pooled per app and stats setting; no run is left out or weighted down.

## Files

- `pool.py`: the script (`python3 -I pool.py .` in this directory).
- `pooled.tsv`: one row per arch, image, source, app, stats (311 groups). Columns: runs in the group, summed eBPF/native run_time_ns and run_cnt (stats on), eBPF and native per call, per-call ratio (eBPF / native), pooled throughput as median(native samples) / median(eBPF samples) and as mean / mean over all samples of the group, sample count.
- `members.tsv`: the 546 runs that went in, each with its own per call and throughput from runs.tsv and its own raw sums.

## Sources and definitions

Run list: dashboard/runs.tsv (all x86 and arm64 full timing runs, 3 x 180 s); image and source per batch: tools/perf-track/batches.tsv; raw numbers read again from each run's details/apps/*.json (x86: corpus/results, arm64: kprog-raw/arm64-spark-run*). Per call = sum of run_time_ns / sum of run_cnt over the programs with at least 100 runs in the phase (the 05-29 parser's bpf_aggregate), summed over all runs of the group. The recomputed per-run ratio equals the runs.tsv per_call in all 225 stats-on runs that have one. Batches without a row in batches.tsv (corpus-<date>, run13, run14) form groups of their own with empty image and source.

## Groups with an image and at least two runs, stats on (per call ns, ratio)

| arch | image | source | app | runs | eBPF ns | native ns | ratio | throughput ratio (stats off, median) |
|---|---|---|---|---|---|---|---|---|
| arm64 | 30e401e37 | 30e401e37 | BCC | 2 | 93.1 | 98.4 | 0.947 | 1.013 (2 runs) |
| arm64 | 30e401e37 | 30e401e37 | Cilium | 2 | 1003.8 | 978.5 | 1.026 | 1.065 (2 runs) |
| arm64 | 30e401e37 | 30e401e37 | Katran | 2 | 163.6 | 173.5 | 0.943 | 0.997 (2 runs) |
| arm64 | 30e401e37 | 30e401e37 | Tetragon | 2 | 448.6 | 322.2 | 1.392 | 1.234 (2 runs) |
| x86 | 30e401e37 | 30e401e37 | Cilium | 2 | 710.0 | 604.5 | 1.175 | 1.193 (2 runs) |
| x86 | 30e401e37 | 30e401e37 | OTel | 2 | 3276.8 | 3414.0 | 0.960 | 0.972 (2 runs) |
| x86 | 30e401e37 | 30e401e37 | Tetragon | 3 | 3042.1 | 1145.2 | 2.656 | 0.998 (4 runs) |
| x86 | 3b5fa4b40 | 3b5fa4b40 | BCC | 2 | 110.9 | 103.2 | 1.075 | 1.009 (1 runs) |
| x86 | 3b5fa4b40 | 3b5fa4b40 | Cilium | 2 | 662.3 | 568.2 | 1.166 | 1.027 (1 runs) |
| x86 | 3b5fa4b40 | 3b5fa4b40 | OTel | 2 | 3251.4 | 3439.6 | 0.945 | 0.979 (1 runs) |
| x86 | d29537538491 | 28feb1363 | Tetragon | 2 | 752.4 | 765.1 | 0.983 | 1.129 (1 runs) |

All other groups, including single-run groups, are in pooled.tsv; their runs are in members.tsv.
