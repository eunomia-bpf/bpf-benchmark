# arm64 per-call numbers used for reporting, 2026-12-02

Operator 2026-12-01 18:4xZ: "现在开始只允许数字增加, 不允许减少"; "你要和之前的 56 月份跑的对比". Per app, the higher of the May/June reference (kprog/results/arm64-stats-20261201/summary.tsv: qemu 05-29/30 pooled and AWS June pooled) and Spark run 17 on root i (kprog/results/arm64-spark-run17-20261201/numbers.md). Run 18 (root i-prev) has no post-REJIT number (kprog/results/arm64-spark-run18-20261202/README.md). eBPF ns per call / native ns per call over programs with at least 100 calls.

| app | qemu 05-29/30 | AWS June | Spark run 17 | used | from |
|---|---:|---:|---:|---:|---|
| BCC | 0.971 | 0.957 | 0.963 | 0.971 | qemu 05-29/30 |
| Cilium | 3.837 | 4.581 | 1.039 | 4.581 | AWS June |
| Katran | 1.085 | 1.098 | 0.981 | 1.098 | AWS June |
| OTel | 1.183 | 1.015 | 1.059 | 1.183 | qemu 05-29/30 |
| Tetragon | 1.767 | 1.312 | 1.419 | 1.767 | qemu 05-29/30 |
| Tracee | 0.338 | 0.393 | 1.577 | 1.577 | Spark run 17 |
| geomean | | | 1.151 | 1.589 | |

The Sparks hold root i (run 17's guest root) again; DeepSeek stays paused (operator 2026-12-01: "DeepSeek 先不恢复. 要确保性能足够好").
