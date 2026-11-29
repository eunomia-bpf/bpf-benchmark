# arm64 timing run 11 on the Sparks (coordinator, 2026-11-29)

Runtime image 83f826c39859 (efda1c107: map binding by full identity and manifest shape, the fix for run 10's Tetragon panic), kernel Image eb774da0. Same procedure as runs 5-10. 10:18Z to 12:49Z (spark-9773) and 12:57Z (spark-d5fe); every segment rc 0, every app status ok. Raw: /workspaces/kprog-raw/arm64-spark-run11/<host>; numbers: summary.py (05-29 evaluator) -> summary.txt.

| App | Per call run 11 (eBPF / native ns) | run 10 | run 9 | run 8 | Throughput stats off run 11 |
|---|---|---|---|---|---|
| OTel | 1.006x (292.3 / 290.5) | 1.054x (293.0 / 277.9) | 1.044x | 1.055x | 1.015x |
| BCC | 0.917x (94.5 / 103.1) | 0.959x (95.4 / 99.4) | 0.905x | 0.971x | 1.037x |
| Cilium | 0.958x (1036.8 / 1082.1) | 0.970x (1044.0 / 1076.2) | 0.822x | 1.020x | 0.883x |
| Tetragon | 1.389x (415.7 / 299.3) | panic | 1.444x | 1.435x | 1.427x |
| Tracee | 1.384x (410.2 / 296.3) | 1.582x (421.7 / 266.6) | 1.267x | 1.645x (old offsets) | 1.558x |
| Katran | 0.957x (178.8 / 186.8) | 0.975x (184.7 / 189.4) | 1.001x | 0.993x | 1.020x |

- Tetragon runs clean in both stats arms with efda1c107.
- Native per call rose from run 10 for OTel (277.9 -> 290.5 ns), Tracee (266.6 -> 296.3 ns) and BCC (99.4 -> 103.1 ns) with the eBPF side about the same; perf compares run 10 and run 11 per program (coordinator 13:2xZ).
