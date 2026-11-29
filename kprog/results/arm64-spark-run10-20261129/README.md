# arm64 timing run 10 on the Sparks (coordinator, 2026-11-29)

Runtime image f4324f7fb6b4 with the activated root 6637b897d (976e15e94: lookups in local callee functions bound by name; ce804e2e2 diagnostics), kernel Image eb774da0 (same as runs 8-9). Same procedure as runs 5-9 (spark-rotate.sh, CPUs 15-19, frozen default workload, spark-9773 OTel/BCC/Cilium, spark-d5fe Tetragon/Tracee/Katran, DeepSeek serving). 07:18Z to 09:48Z (spark-9773) and 09:34Z (spark-d5fe). Raw: /workspaces/kprog-raw/arm64-spark-run10/<host>; numbers: summary.py (05-29 evaluator) -> summary.txt.

| App | Per call run 10 (eBPF / native ns) | run 9 | run 8 | Throughput stats off run 10 |
|---|---|---|---|---|
| OTel | 1.054x (293.0 / 277.9) | 1.044x | 1.055x | 1.020x |
| BCC | 0.959x (95.4 / 99.4) | 0.905x | 0.971x | 1.036x |
| Cilium | 0.970x (1044.0 / 1076.2) | 0.822x | 1.020x | 0.919x |
| Tetragon | guest kernel panic in both stats arms (rc=none) | 1.444x | 1.435x | - |
| Tracee | 1.582x (421.7 / 266.6) | 1.267x | 1.645x | 1.412x |
| Katran | 0.975x (184.7 / 189.4) | 1.001x | 0.993x | 0.999x |

- 976e15e94 recovered most of run 9's native increase: native per call Cilium 1314.7 -> 1076.2 ns, BCC 105.2 -> 99.4 ns, Tracee 315.6 -> 266.6 ns.
- Tetragon panicked the guest in native generic_kprobe (+0x1710, str w8,[x0],#4 with a user-space x0) in both stats arms: the scratch map string_prefix_maps_heap was bound by its truncated name to the outer ARRAY_OF_MAPS type. Fixed in efda1c107 (x86 and arm64); the repaired arm64 image 83f826c39859 passed Tetragon in the TCG check (2861f14c3).
- Tracee's run 8 value read old task_struct offsets (48/40/28/16 where the kernel has 2320/2272/2256/2360, 24695bbf0): run 8's Tracee number came from a defect.
