# arm64 run 17 per call (stats on), root i

eBPF ns per call / native ns per call over programs with at least 100 calls in the run, from each run's details/apps/*.json on the Sparks (computed by the coordinator 2026-12-02T02:0xZ).

| app | run | per call | eBPF ns / native ns | programs |
|---|---|---:|---|---|
| OTel | arm64_qemu_corpus_19700101_000002_852634 (spark-9773) | 1.059 | 261.3 / 246.9 | 1 / 1 |
| BCC | arm64_qemu_corpus_19700101_000002_401464 (spark-9773) | 0.963 | 93.0 / 96.5 | 12 / 12 |
| Cilium | arm64_qemu_corpus_19700101_000002_441202 (spark-9773) | 1.039 | 1003.4 / 965.7 | 2 / 2 |
| Tetragon | arm64_qemu_corpus_19700101_000002_659850 (spark-d5fe) | 1.419 | 446.2 / 314.4 | 21 / 23 |
| Tracee | arm64_qemu_corpus_19700101_000002_584457 (spark-d5fe) | 1.577 | 333.5 / 211.4 | 39 / 39 |
| Katran | arm64_qemu_corpus_19700101_000002_178698 (spark-d5fe) | 0.981 | 162.3 / 165.4 | 1 / 1 |

Comparison with the May/June arm64 reference (kprog/results/arm64-stats-20261201/summary.tsv, the higher of qemu 05-29/30 and AWS June per app; coordinator's fluctuation band 3%): BCC 0.963 vs 0.971 and Tracee 1.577 vs 0.393 keep the current code; OTel 1.059 vs 1.183, Cilium 1.039 vs 4.581, Tetragon 1.419 vs 1.767 and Katran 0.981 vs 1.098 go back to the May/June P (root i-prev, bf83bfe50e) for run 18.
