# arm64 Spark KVM timing run 17, 2026-12-01

- Guest root: root i (kprog/results/bench-path-diff-20261201/README.md), built 22:5xZ from HEAD after b961249634 (loader installs P only, no B generation at load), 5aac302f8b and 5e5aa5d07b. Image `bpf-benchmark/runner-runtime:arm64` id sha256:248a36b5d66f4c1a17ff4894c16bd7dfb3c1e44166a9283a1e515dd9d605404d; libnative_loader.so sha256 prefix 691b851b2ffe (md5 a00ab2387cb1b7c026a749419b0e37bd). bpf-benchmark commit at HEAD when staged: 2d580b5303.
- Root location in the Workspace: .cache/qemu-arm64-root. Copied to both Sparks as tar+zstd (run17-root.tar.zst, 2569630793 bytes, md5 4891c76142c036bf6a92a02f6d6863f8) over HTTP from the Workspace pod (temporary python http.server, stopped afterwards). Both Sparks: md5 equal, 24086 entries extracted into W/root, loader sha256 prefix 691b851b2ffe.
- Kernel Image: md5 065adde5e59bd2c7e5849a33265ac514 on both Sparks, unchanged (`Linux version 7.0.0-rc2+`); root modules directory (artifacts/lib/modules) 7.0.0-rc2+.
- qemu-run.template: md5 1535afabe8e26bce3ae605f46386c20f, equal to root i's qemu-run.sh. spark-rotate.sh: md5 242974125cc9dc388d310a0be6d23d24 on both, equal to kprog/perf/one-image-arm64/spark-rotate.sh.

| Spark | start (UTC) | ORDER |
|---|---|---|
| spark-d5fe (ssh spark2) | 2026-12-01T23:25:45Z | tetragon/observer tracee/monitor katran |
| spark-9773 (ssh spark1) | 2026-12-01T23:25:51Z | otelcol-ebpf-profiler/profiling bcc/set cilium/agent |

spark-9773 had been lent to another team; the team reported it free at 23:09Z and docker ps and pgrep showed no non-kprog container or qemu before the start.

Command (W=/home/yunwei37/kprog-arm64, ORDER as in the table), container kprog-arm64-timing-run17 on both:

    docker run -d --name kprog-arm64-timing-run17 --cpuset-cpus 15-19 --device /dev/kvm -v $W:$W -e ORDER="..." kprog-qemu-arm64:24.04 bash $W/spark-rotate.sh

Each Spark's progress.log has a `run 17 start` line before the first `start` line. First log lines: spark-d5fe `app_start tetragon/observer` and `measurement_start baseline`; spark-9773 `app_start otelcol-ebpf-profiler/profiling` and `measurement_start baseline`.

Kept state on each Spark: root.run16-20261201 (root h), Image.run16-20261201 (md5 065adde5e59bd2c7e5849a33265ac514), older roots root.* and Image.*. Run 16's containers are left as they were. Transfer copies W/run17-root.tar.zst deleted on both Sparks; in the Workspace /var/tmp/kprog-tmp/run17/ keeps only run17-root.md5, pack.log and the done flag (the archive was deleted). W/run16-root.tar.zst and /var/tmp/kprog-tmp/run16* from run 16 were left alone.
