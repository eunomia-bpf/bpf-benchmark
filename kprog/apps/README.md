# kprog Application Catalog and Reproduction Guide

Per-application index of the six real-world eBPF applications evaluated on x86-64 and AArch64.
Each application directory records its pinned upstream submodule commit, native C/header sources under `vendor/bpf/`, staged x86-64 and AArch64 native manifests, verifier status, and exact build/reproduction commands using the frozen runtime recipes (`kprog/perf/one-image/` and `kprog/perf/one-image-arm64/`).

| Application | Corpus Target | Upstream Commit | Source Files | Native Entries (x86 / arm64) | Verifier Accepted (x86 / arm64) | Frozen Baseline (x86 / arm64) |
| --- | --- | --- | ---: | :---: | :---: | :---: |
| [Katran](katran/README.md) | `katran` | `3f3a3dae` | 30 | 3 / 3 | 1/1 / 1/1 | 1.202x / 1.098x |
| [BCC (libbpf-tools)](bcc/README.md) | `bcc/set` | `07ca7ba9` | 23 | 29 / 29 | 25/25 / 24/24 | 1.075x / 0.971x |
| [OpenTelemetry eBPF Profiler](otelcol-ebpf-profiler/README.md) | `otelcol-ebpf-profiler/profiling` | `2689a43` | 34 | 26 / 26 | 13/14 / 6/6 | 1.026x / 1.183x |
| [Cilium](cilium/README.md) | `cilium/agent` | `1b721c2964` | 159 | 85 / 85 | 59/64 / 28/28 | 1.297x / 4.581x |
| [Tetragon](tetragon/README.md) | `tetragon/observer` | `8ca052908` | 106 | 93 / 93 | 99/117 / 66/115 | 1.299x / 1.767x |
| [Tracee](tracee/README.md) | `tracee/monitor` | `0c93eb3d2` | 33 | 113 / 113 | 155/169 / 152/156 | 2.476x / 1.645x |

Geomean frozen baselines across all six applications: **x86-64 `1.330x`**, **AArch64 `1.600x`**.

> **Relationship to the OSDI draft paper (`NativeBPF`, 2026-12-08):** The table above tracks
> the broader 6-application reproduction catalog with post-2026-12-08 `master` verifier counts
> and historical cross-platform `Frozen Baseline` references (`kprog/results/arm64-reported-20261202`).
> The OSDI draft paper (`docs/kprog-simulator-in-ebpf/` @ `e2fa90eb`) evaluates the four
> production applications (`Cilium`, `Katran`, `Tetragon`, `Tracee`) on unified x86-64 KVM
> (**1.50×** per-call / **1.36×** throughput geomean) and physical NVIDIA DGX Spark Cortex-X925 KVM
> (**1.26×** per-call / **1.21×** throughput geomean), with **260/346 (75.1%)** x86-64 and
> **214/296 (72.3%)** AArch64 unmodified verifier acceptance. See
> [`kprog/docs/evaluation.md`](../docs/evaluation.md) and
> [`kprog/results/osdi-paper-summary.json`](../results/osdi-paper-summary.json).

## Quick Commands

```sh
# List all six applications and their targets
./kprog/apps/run.sh list

# Run verifier shaping unit tests
./kprog/apps/run.sh unit

# Functional x86-64 KVM reproduction (1x10s, stats on) for one app or all six
./kprog/apps/run.sh check-x86 katran
./kprog/apps/run.sh check-x86 all

# Build native objects for one app on x86-64 or AArch64
./kprog/apps/run.sh build-x86 katran
./kprog/apps/run.sh build-arm64 katran
```

For AArch64 native KVM runs on Spark hosts (`spark-d5fe` / `spark-9773`), see each application's README or `kprog/perf/one-image-arm64/spark-rotate.sh`.
