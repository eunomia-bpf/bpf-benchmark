# Six-Application x86-64 and AArch64 Reproduction Receipt (2026-12-14)

- **Repository HEAD**: `611199060a` (`kprog/apps/` per-application catalog & unified runner)
- **Verifier unit tests**: `33 / 33` passed (`26 / 26` x86 unit tests + `7 / 7` ARM64 signed-select tests)
- **x86-64 sole runtime image**: `bpf-benchmark/kprog:current` `sha256:8352099b28a2f82c07d67d6182ed4c5e71296af4236c5fc761c8ee0f2330f55e` (rebuilt in place from `611199060a` with post-`b961249634` P-only `libnative_loader.so`, replacing pre-`b961249634` `25cba9335130`; build log `/workspaces/kprog-raw/builds/one-image-20261214T0956Z.log`)
- **AArch64 KVM hosts**: `spark-d5fe` (`katran`, `tetragon/observer`, `tracee/monitor`) and `spark-9773` (`bcc/set`, `otelcol-ebpf-profiler/profiling`, `cilium/agent`), staged `/home/yunwei37/kprog-arm64` (`root i` / `root.run17-20261201`), `kprog-qemu-arm64:24.04`, CPUs `15-19`, `/dev/kvm`.
- **Settings**: `SAMPLES=1`, `WORKLOAD_DURATION=10`, `BPFREJIT_CORPUS_BPF_STATS=1`, `SKIP_REJIT=norejit`, `NATIVE_LOADER_MODE=post`. Metric is aggregate eBPF `ns/call` divided by native `ns/call` across programs with `>= 100` calls.

## x86-64 KVM (`lab`, CPUs 0-7, `image=8352099b28a2`)

| Application | Status | Repro `1x10s` per-call (eBPF → native ns) | Speedup | Frozen `3x180s` (`d29537538491`) | Run Directory |
| --- | :---: | :---: | ---: | ---: | --- |
| `katran` | `ok` (`rc=0`) | `177.2 → 165.0 ns` (1/1 progs) | `1.074x` | `1.202x` (`196.9 / 163.9`) | `x86_kvm_corpus_20261214_102829_063858` |
| `bcc/set` | `ok` (`rc=0`) | `111.4 → 101.5 ns` (13/13 progs) | `1.098x` | `1.075x` (`115.9 / 107.8`) | `x86_kvm_corpus_20261214_103106_905376` |
| `otelcol-ebpf-profiler` | `ok` (`rc=0`) | `3140.0 → 3229.3 ns` (1/1 progs) | `0.972x` | `1.026x` (`3168.7 / 3088.5`) | `x86_kvm_corpus_20261214_103436_157453` |
| `cilium/agent` | `ok` (`rc=0`) | `578.3 → 434.4 ns` (2/2 progs) | `1.331x` | `1.297x` (`715.9 / 551.9`) | `x86_kvm_corpus_20261214_103740_343445` |
| `tetragon/observer` | `ok` (`rc=0`) | `610.4 → 545.8 ns` (21/19 progs) | `1.118x` | `1.299x` (`768.6 / 591.6`) | `x86_kvm_corpus_20261214_104110_088486` |
| `tracee/monitor` | `ok` (`rc=0`) | `365.9 → 147.9 ns` (40/40 progs) | `2.474x` | `2.476x` (`368.7 / 148.9`) | `x86_kvm_corpus_20261214_104610_840815` |
| **Geomean (6 apps)** | **6 / 6 `ok`** | — | **`1.271x`** | **`1.330x`** | `/workspaces/kprog-raw/apps-repro-x86-v2/summary-run.log` |

## AArch64 KVM (`spark-d5fe` & `spark-9773`, CPUs 15-19, `root i`)

| Application | Host | Status | Repro `1x10s` per-call (eBPF → native ns) | Speedup | Spark `run 17` / `run 19` ref | Run Directory |
| --- | --- | :---: | :---: | ---: | ---: | --- |
| `katran` | `spark-d5fe` | `ok` (`rc=0`) | `164.7 → 166.8 ns` (1/1 progs) | `0.987x` | `0.981x` / `0.982x` | `arm64_qemu_corpus_19700101_000004_542542` |
| `bcc/set` | `spark-9773` | `ok` (`rc=0`) | `95.2 → 98.3 ns` (11/11 progs) | `0.968x` | `0.971x` (run 8) | `arm64_qemu_corpus_19700101_000003_026979` |
| `otelcol-ebpf-profiler` | `spark-9773` | `ok` (`rc=0`) | `277.2 → 257.5 ns` (1/1 progs) | `1.077x` | `1.059x` / `1.021x` | `arm64_qemu_corpus_19700101_000002_623366` |
| `cilium/agent` | `spark-9773` | `ok` (`rc=0`) | `1011.0 → 966.5 ns` (2/2 progs) | `1.046x` | `1.039x` / `1.059x` | `arm64_qemu_corpus_19700101_000002_704208` |
| `tetragon/observer` | `spark-d5fe` | `ok` (`rc=0`) | `361.3 → 301.6 ns` (21/19 progs) | `1.198x` | `1.419x` / `1.405x` | `arm64_qemu_corpus_19700101_000002_446244` |
| `tracee/monitor` | `spark-d5fe` | `ok` (`rc=0`) | `331.2 → 216.3 ns` (35/35 progs) | `1.531x` | `1.645x` (run 8) | `arm64_qemu_corpus_19700101_000004_811936` |
| **Geomean (6 apps)** | — | **6 / 6 `ok`** | — | **`1.118x`** | **`1.161x`** (Spark run 8) | `/home/yunwei37/kprog-arm64/repro-20261214/summary.log` |
