# OpenTelemetry eBPF Profiler (`otelcol-ebpf-profiler`)

- **Corpus target**: `otelcol-ebpf-profiler/profiling`
- **Upstream submodule**: `vendor/repos/opentelemetry-ebpf-profiler` @ `2689a43`
- **Native source tree**: `vendor/bpf/otel` (34 source files)
- **Native build target**: `vendor/bpf/Makefile` -> `native-otel`
- **Staged native entries**: x86-64 `26`, AArch64 `26`
- **Stock-verifier status (`vindex.tsv`)**: x86-64 `13/14`, AArch64 `6/6`
- **Frozen performance baseline**: x86-64 `1.026x`, AArch64 `1.183x`

## Build Native Objects

```sh
# x86-64
make -C vendor/bpf ARCH=x86 VMLINUX_BTF=/workspaces/.agent-state/kprog-ck/build-x86/vmlinux native-otel

# AArch64
make -C vendor/bpf ARCH=arm64 VMLINUX_BTF=/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux native-otel
```

## Reproduce Execution

```sh
# x86-64 KVM functional check (1x10s, stats on)
make -f kprog/perf/one-image/Makefile corpus APPS=otelcol-ebpf-profiler/profiling SAMPLES=1 WORKLOAD_DURATION=10 BPFREJIT_CORPUS_BPF_STATS=1

# x86-64 KVM full timing (3x180s)
make -f kprog/perf/one-image/Makefile corpus APPS=otelcol-ebpf-profiler/profiling SAMPLES=3 WORKLOAD_DURATION=180 BPFREJIT_CORPUS_BPF_STATS=0

# AArch64 QEMU check
make -f kprog/perf/one-image-arm64/Makefile corpus APPS=otelcol-ebpf-profiler/profiling SAMPLES=1 WORKLOAD_DURATION=10 BPFREJIT_CORPUS_BPF_STATS=1

# AArch64 Spark KVM timing (run on an AArch64 KVM host with /home/yunwei37/kprog-arm64 staged)
docker run --rm --cpuset-cpus 15-19 --device /dev/kvm -v /home/yunwei37/kprog-arm64:/home/yunwei37/kprog-arm64 -e ORDER='otelcol-ebpf-profiler/profiling' kprog-qemu-arm64:24.04 bash /home/yunwei37/kprog-arm64/spark-rotate.sh
```

See [`manifest.json`](manifest.json) for the full source file list and SHA-256 hashes.
