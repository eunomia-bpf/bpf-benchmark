# arm64 per-call statistics, all sources (2026-12-01)

Operator 2026-12-01 18:2xZ: "算了, 你统计 arm 的就好." and earlier "arm 不跑了. 恢复 5/29 的".

Ratio = eBPF ns per call / native ns per call, stats on. Pooled = (sum eBPF ns / sum eBPF calls) / (sum native ns / sum native calls) over every run of the group; no run is left out.
Sources: `kprog/results/timing-history-20261127/all-runs.tsv` (arm64_qemu, aws_arm64) and `kprog/results/pooled-timing-20261201/members.tsv` (Spark runs 5-13). `arm_stats.py` writes `stats.tsv` (per source and app: runs, min, median, max, pooled, run ids) and `summary.tsv`.

## Pooled per family (runs in brackets)

| family | BCC | Cilium | Katran | OTel | Tetragon | Tracee | geomean |
|---|---|---|---|---|---|---|---|
| qemu 2026-05-29/30 | 0.971 (5) | 3.837 (5) | 1.085 (2) | 1.183 (2) | 1.767 (1) | 0.338 (2) | 1.191 |
| aws arm64 2026-06 | 0.957 (4) | 4.581 (3) | 1.098 (3) | 1.015 (1) | 1.312 (1) | 0.393 (46) | 1.167 |
| Spark runs 5-13 | 0.943 (8) | 0.982 (7) | 0.961 (7) | 1.029 (7) | 1.403 (6) | 1.509 (6) | 1.117 |
| other qemu runs (run ids dated 1970-01-01) | 0.922 (19) | 1.001 (10) | 1.035 (16) | 1.255 (12) | 0.964 (11) | - | - |

Reported arm64 numbers: the 2026-05-29/30 runs (operator 2026-12-01 18:1xZ "恢复 5/29 的").
