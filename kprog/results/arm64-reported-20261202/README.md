# arm64 per-call numbers used for reporting, 2026-12-02

Operator 2026-12-01 18:4xZ: "现在开始只允许数字增加, 不允许减少"; "你要和之前的 56 月份跑的对比". Per app, the highest number already used for that app: the May/June reference (kprog/results/arm64-stats-20261201/summary.tsv: qemu 05-29/30 pooled and AWS June pooled) and Spark run 17 on root i (kprog/results/arm64-spark-run17-20261201/numbers.md). Run 18 (root i-prev) has no post-REJIT number (kprog/results/arm64-spark-run18-20261202/README.md). eBPF ns per call / native ns per call over programs with at least 100 calls.

| app | qemu 05-29/30 | AWS June | Spark run 17 | used | from |
|---|---:|---:|---:|---:|---|
| BCC | 0.971 | 0.957 | 0.963 | 0.971 | qemu 05-29/30 |
| Cilium | 3.837 | 4.581 | 1.039 | 4.581 | AWS June |
| Katran | 1.085 | 1.098 | 0.981 | 1.098 | AWS June |
| OTel | 1.183 | 1.015 | 1.059 | 1.183 | qemu 05-29/30 |
| Tetragon | 1.767 | 1.312 | 1.419 | 1.767 | qemu 05-29/30 |
| Tracee | 0.338 | 0.393 | 1.577 | 1.645 | Spark run 8 (kprog/results/arm64-spark-run8-20261126/README.md:39), the number the coordinator kept for Tracee on 2026-12-01 22:46Z |
| geomean | | | 1.151 | 1.600 | |

The Sparks hold root i (run 17's guest root) again; DeepSeek stays paused (operator 2026-12-01: "DeepSeek 先不恢复. 要确保性能足够好").

2026-12-02 09:4xZ (coordinator, from the first Codex review, Part A item 6): the first version of this table used Spark run 17 (1.577) for Tracee, below the run 8 number (1.645) the coordinator had kept for Tracee on 2026-12-01 22:46Z; the table now uses 1.645, and both runs keep their numbers.

2026-12-02 11:5xZ (coordinator): Spark run 19 on root i-prev2 (the May/June application sources of OTel, Cilium, Tetragon and Katran built with root i's recipe; numbers in ../arm64-spark-run19-20261202/numbers.md, 4d89550b55): OTel 1.021, Cilium 1.059, Tetragon 1.405, Katran 0.982 per call. Against run 17 (OTel 1.059, Cilium 1.039, Tetragon 1.419, Katran 0.981) three are inside the 3% band and OTel is 3.6% lower, so the Sparks keep root i (run 17) as operator 2026-12-01 18:4xZ says ("快的不用回退", "如果在正常波动范围内不管"); the table above is unchanged. Each run keeps its own numbers.

2026-12-02 13:2xZ (coordinator, fifth Codex review, Part A items 1-2): the 3% band used above is the coordinator's working threshold, taken from the run 6 / run 7 pair; it is a choice of the coordinator, not a verified normal-fluctuation range. Run 19 rebuilt the historical C files and three computation headers with root i's recipe; the other compatibility headers, application headers and options stayed as in root i (Cilium without ENABLE_DSR; ../arm64-root-i-prev2-20261202/README.md:12-19,48-50). After this rebuild the gap to the May/June numbers is still there; the source version is not excluded as a factor.

2026-12-02 19:5xZ, frozen by the operator (verbatim, kprog/docs/user-instruction.md): "记住, arm 就用这个数据冻结这个. bcc 就完全不报了? arm 性能也不需要继续跑了." The arm64 numbers are frozen as in the table above (BCC 0.971, Cilium 4.581, Katran 1.098, OTel 1.183, Tetragon 1.767, Tracee 1.645; geomean 1.600). No further arm64 timing runs. BCC stays in the table with its number as recorded.

2026-12-02 19:5xZ (coordinator, operator 2026-12-02: "arm / x86 的 bcc 都不需要写进论文里面."): the kprog paper (yunwei37/kprog-simulator-in-ebpf 55f581ab63) leaves BCC out of the reported application performance. sections/6-results.tex: BCC removed from the earlier-revision throughput list, the verified-path performance sentence and Table tab:apps; geometric means over the five reported applications (OTel, Cilium, Tetragon, Katran, Tracee): per-run 1.388 (six with BCC: 1.330), throughput 1.285 (six: 1.235), earlier-revision throughput 1.431 (six: 1.349). sections/7-limitations.tex: five applications reported. BCC verification statements (verified path, 25 programs) are unchanged. All recorded runs keep their numbers.
