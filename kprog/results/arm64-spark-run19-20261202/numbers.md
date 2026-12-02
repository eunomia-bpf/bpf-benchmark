# arm64 run 19 per call (stats on), root i-prev2

Receipt commit 6fce2d0251; staging commit e86d3cab5338ebde65561e4366b87e105b0d77da.
eBPF ns per call / native ns per call over programs with at least 100 calls.
The supplied percall.py was run with sudo python3 - on each Spark, changing its run 17 start marker to run 19 start.
The exact script and its output are retained in each Spark directory as run19-percall.py and percall.txt.
All eight phases ended with rc=0. Spark-9773 finished at 11:46:08Z; spark-d5fe finished at 11:47:19Z.

| app | run 19 stats-on run id | per call | eBPF ns / native ns | programs eBPF / native | run 17 per call | qemu May 29/30 | AWS June |
|---|---|---:|---|---|---:|---:|---:|
| OTel | arm64_qemu_corpus_19700101_000003_102906 | 1.021 | 254.1 / 249.0 | 1 / 1 | 1.059 | 1.183 | 1.015 |
| Cilium | arm64_qemu_corpus_19700101_000002_285595 | 1.059 | 1010.0 / 954.2 | 2 / 2 | 1.039 | 3.837 | 4.581 |
| Tetragon | arm64_qemu_corpus_19700101_000002_205989 | 1.405 | 438.6 / 312.1 | 23 / 23 | 1.419 | 1.767 | 1.312 |
| Katran | arm64_qemu_corpus_19700101_000002_964201 | 0.982 | 163.3 / 166.3 | 1 / 1 | 0.981 | 1.085 | 1.098 |

Run 17 and May/June references are from ../arm64-reported-20261202/README.md.
Run 17 counted programs, from ../arm64-spark-run17-20261201/numbers.md:
OTel 1/1, Cilium 2/2, Tetragon 21/23, Katran 1/1.
BCC and Tracee were not run in run 19.
