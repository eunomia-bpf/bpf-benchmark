# x86 rotate on 4ac11a36f634 (coordinator, 2026-11-28/29)

Item 4 of the 2026-11-28T15:52Z re-plan. Frozen entry with its defaults (`make -C kprog/perf/one-image rotate`: 3 x 180 s per arm, stats off then on, all six apps breadth first), chain.sh (3c4a507d8), 2026-11-28T23:17:17Z to 2026-11-29T04:38:45Z, all twelve segments rc 0, status ok, three samples each. The image carries f4c989f4c (inner-map identity across joins), the CO-RE header route (ea305714b..d9dc8863f), 9c45af5ce (written local globals in the app data maps) and 989b76dd6 (initializer-only globals folded); the six-app check passed on the same image (173e56b24). Numbers from the 05-29 parser: `python3 summarize.py progress.log` -> summary.tsv. Raw data: /workspaces/kprog-raw/coordinator/x86-rotate-20261129.

| App | Per call (eBPF / native ns) | 11-28 rotate, 6b88 | Real 05-29 per call | Throughput stats off | 11-28 | Throughput stats on |
|---|---|---|---|---|---|---|
| OTel | 1.034x (3192.4 / 3087.1) | 1.054x (3201.8 / 3038.8) | 14.812x (defect) | 1.037x | 1.074x | 1.007x |
| BCC | 1.127x (117.0 / 103.8) | 1.041x (103.9 / 99.8) | 1.010x | 1.034x | 0.877x | 1.172x |
| Cilium | 1.366x (745.3 / 545.5) | 1.234x (713.8 / 578.7) | 1.863x | 1.107x | 1.032x | 1.218x |
| Tetragon | 1.240x (794.8 / 641.0) | 1.262x (732.2 / 580.0) | 2.230x | 1.109x | 1.406x | 1.068x |
| Tracee | 2.279x (366.8 / 160.9) | 2.181x (364.6 / 167.2) | 0.981x | 2.492x | 1.862x | 1.621x |
| Katran | 1.126x (190.9 / 169.6) | 1.028x (174.5 / 169.8) | 1.252x (defect) | 1.085x | 1.030x | 1.031x |

- Per call at or above 1.20x: Cilium, Tetragon, Tracee. Throughput at or above 1.30x: Tracee (stats off 2.492x, stats on 1.621x).
- Below the real 05-29 per call: Cilium (05-29-era native skipped the per-packet trace notification, d811619fe) and Tetragon (05-29 source carried the branch-origin defect fixed in 2d006f5d8; under the frozen workload the native phase also runs more active policies than the eBPF phase, ce4077b4b).
- Native per call fell for Cilium (578.7 -> 545.5 ns) and Tracee (167.2 -> 160.9 ns) and rose for Tetragon (580.0 -> 641.0 ns) and OTel (3038.8 -> 3087.1 ns); the eBPF side also moved between the two runs (BCC 103.9 -> 117.0, Katran 174.5 -> 190.9, Tetragon 732.2 -> 794.8 ns). Perf compares the two images per program (coordinator 05:2xZ).
