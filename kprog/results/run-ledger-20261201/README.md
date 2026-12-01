# Run ledger, 2026-12-01

Operator 2026-12-01 17:4x-18:0xZ (verbatim in kprog/docs/user-instruction.md): "所有运行的数据是不是都忠实记录了? 如何确保这个事情不会发生?", data is never marked invalid, records tie to commits.

## What is in the ledger

- `ledger.tsv`: one row per run. Columns: run id, arch, environment, started, ended, commit or image or root id, apps, samples, workload seconds, stats, per-call and throughput, completeness, raw-data location.
  - 4619 rows, one for every `corpus/results/*/metadata.json` of any status: 3405 complete, 1107 error (the error message is in the completeness column), 110 still marked running (launcher stopped or lost, last update given), 17 with another status or an unreadable file. Environments: x86 KVM, x86 docker, arm64 QEMU (including the Spark guests, labelled), AWS arm64 and AWS x86. Per-call and throughput numbers are packed in one column as `App[stats on/off] per-call X thr Y`; the same numbers, one per line, are in `ledger-apps.tsv`.
  - 20 hand-written rows first: Spark runs 5 to 15 (run 12 stopped by the coordinator with no result retained, run 13 stopped 04:47Z, run 14 stopped 04:16Z, run 15 stopped 17:31Z, each with the windows that finished), arm64 checks 4, 5, 5b, 5c, 6, and the x86 verification and replay runs of today (x86verify, x86full, x86replay, the x86 rotate 6e60b13603fd stopped at Cilium stats off).
- `ledger-apps.tsv`: one row per run, app, stats with per-call (eBPF ns / native ns), throughput, counted programs. Sources: `kprog/results/timing-history-20261127/all-runs.tsv` (x86 KVM, x86 docker, arm64 QEMU 05-29/30, AWS arm64 June), `/workspaces/.agent-state/kprog-lanes/dashboard/runs.tsv`, `kprog/results/arm64-timing-audit-20261201/collect.tsv` (Spark runs 5 to 14), with image and source commit from `tools/perf-track/batches.tsv`.
- `lost-data.tsv`: raw data that was lost, when, and why (2026-12-01T03:19:36Z eviction, 13:36Z OOM restart, Spark run 12 containers).
- `build_ledger.py` regenerates both ledgers; nothing is filtered.

Limits of what the ledger could read: commit or image ids come from `batches.tsv` through the dashboard rows, so runs outside the dashboard (10 s checks, runs before 11-20, error and running records) show the id as empty. Verification checks before 2026-11-30 live in the kprog/results verification directories and are not enumerated row by row. Per-app numbers of Spark run 15 do not exist (no window finished); its raw container is on spark-d5fe.

## arm64 reference

The reported arm64 numbers are the 05-29 and 05-30 runs (`arm64_qemu_corpus_recorded_20260529_*` and `arm64_qemu_corpus_recorded_20260530_*`, per call, from `kprog/results/timing-history-20261127/all-runs.tsv`). Operator 2026-12-01 18:1xZ: "arm 不跑了. 恢复 5/29 的". `arm64-reference.tsv` lists those runs, the June AWS arm64 runs (`aws_arm64_*`) and the Spark runs 5 to 15 (from `kprog/results/arm64-timing-audit-20261201/collect.tsv`) side by side as numbers: run id, environment, samples, seconds, app, stats, eBPF ns, native ns, per-call ratio, throughput median.
