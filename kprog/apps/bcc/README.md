# BCC (libbpf-tools) (`bcc`)

- **Corpus target**: `bcc/set`
- **Upstream submodule**: `vendor/repos/bcc` @ `07ca7ba9`
- **Native source tree**: `vendor/bpf/bcc` (23 source files)
- **Native build target**: `vendor/bpf/Makefile` -> `native-bcc`
- **Staged native entries**: x86-64 `29`, AArch64 `29`
- **Stock-verifier status (`vindex.tsv`)**: x86-64 `25/25`, AArch64 `24/24`
- **Frozen performance baseline**: x86-64 `1.075x`, AArch64 `0.971x`

## Build Native Objects

```sh
# x86-64
make -C vendor/bpf ARCH=x86 VMLINUX_BTF=/workspaces/.agent-state/kprog-ck/build-x86/vmlinux native-bcc

# AArch64
make -C vendor/bpf ARCH=arm64 VMLINUX_BTF=/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux native-bcc
```

## Reproduce Execution

```sh
# x86-64 KVM functional check (1x10s, stats on)
make -f kprog/perf/one-image/Makefile corpus APPS=bcc/set SAMPLES=1 WORKLOAD_DURATION=10 BPFREJIT_CORPUS_BPF_STATS=1

# x86-64 KVM full timing (3x180s)
make -f kprog/perf/one-image/Makefile corpus APPS=bcc/set SAMPLES=3 WORKLOAD_DURATION=180 BPFREJIT_CORPUS_BPF_STATS=0

# AArch64 QEMU check
make -f kprog/perf/one-image-arm64/Makefile corpus APPS=bcc/set SAMPLES=1 WORKLOAD_DURATION=10 BPFREJIT_CORPUS_BPF_STATS=1

# AArch64 Spark KVM timing (run on an AArch64 KVM host with /home/yunwei37/kprog-arm64 staged)
docker run --rm --cpuset-cpus 15-19 --device /dev/kvm -v /home/yunwei37/kprog-arm64:/home/yunwei37/kprog-arm64 -e ORDER='bcc/set' kprog-qemu-arm64:24.04 bash /home/yunwei37/kprog-arm64/spark-rotate.sh
```

See [`manifest.json`](manifest.json) for the full source file list and SHA-256 hashes.
