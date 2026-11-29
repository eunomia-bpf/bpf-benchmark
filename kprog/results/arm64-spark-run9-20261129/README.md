# arm64 timing run 9 on the Sparks (coordinator, 2026-11-29)

Item 5 of the 2026-11-28T15:52Z re-plan (kprog/docs/todo.md section 0). Runtime image 43f4b317480f with the activated guest root eb4a16a9e (common fixes up to 989b76dd6, CO-RE header route), kernel Image eb774da0 (same as run 8). Same procedure as runs 5-8: spark-rotate.sh in a container on CPUs 15-19, 4 vCPU KVM guest, frozen default workload (3 x 180 s per arm, stats off then on), spark-9773 runs OTel, BCC, Cilium and spark-d5fe runs Tetragon, Tracee, Katran; DeepSeek kept serving on both. Started 01:19Z, ended 03:49Z (spark-9773) and 03:58Z (spark-d5fe); every segment rc 0, every app status ok. Raw data: /workspaces/kprog-raw/arm64-spark-run9/<host>. Numbers: summary.py (the 05-29 evaluator, as for run 8), output in summary.txt.

| App | Per call run 9 (eBPF / native ns) | Per call run 8 | Throughput stats off run 9 | run 8 |
|---|---|---|---|---|
| OTel | 1.044x (291.3 / 278.9) | 1.055x (253.6 / 240.4) | 1.004x | 0.999x |
| BCC | 0.905x (95.2 / 105.2) | 0.971x (94.6 / 97.5) | 1.036x | 1.021x |
| Cilium | 0.822x (1081.3 / 1314.7) | 1.020x (988.4 / 969.4) | 1.031x | 1.009x |
| Tetragon | 1.444x (425.0 / 294.3) | 1.435x (447.8 / 312.1) | 1.359x | 1.230x |
| Tracee | 1.267x (399.7 / 315.6) | 1.645x (334.2 / 203.1) | 1.327x | 1.512x |
| Katran | 1.001x (181.1 / 181.0) | 0.993x (164.2 / 165.3) | 1.028x | 1.015x |

Per call fell against run 8 for Cilium (native 969.4 -> 1314.7 ns), Tracee (203.1 -> 315.6 ns) and BCC (97.5 -> 105.2 ns); the eBPF side also moved (Cilium 988 -> 1081, Tracee 334 -> 400 ns). Between run 8 (b993404db) and run 9 the arm64 native path took ee7f45f55 (caller-saved map facts dropped across calls), ab9b772c8, ce2067e7e (frozen fold), 2d006f5d8, the CO-RE header route, 9c45af5ce and 989b76dd6. The per-program comparison that attributes the native increase is perf's next item (coordinator 04:4xZ).
