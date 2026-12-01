# arm64 Spark KVM timing run 16, 2026-12-01

- Guest root: root h (kprog/results/arm64-perf-analysis-20261130/root-20261201h.md), source commit 58195ec653, image sha256:566670756e7a666ba593cc7912fd881202d85cc4066d10c3f60c1d9f9a163882, native-link sha256 ee0b05a27c8c....
- Root location in the Workspace: .cache/qemu-arm64-root (24484 entries, 7.3 GiB). Copied to both Sparks as tar+zstd (run16-root.tar.zst, 2571842597 bytes, md5 85b875699871d77afb9f8e747d9ebfd3) over HTTP from the Workspace pod; both Sparks extracted 24484 entries, native-link sha256 prefix ee0b05a27c8c.
- Kernel Image: md5 065adde5e59bd2c7e5849a33265ac514 on both Sparks and in the Workspace arm64 build (build-arm64/arch/arm64/boot/Image); `Linux version 7.0.0-rc2+`, root modules directory 7.0.0-rc2+. The Image was not replaced.
- qemu-run.template: md5 1535afabe8e26bce3ae605f46386c20f, equal to the qemu-run.sh inside root h; no diff, not regenerated.
- spark-rotate.sh: md5 242974125cc9dc388d310a0be6d23d24 on both Sparks, equal to kprog/perf/one-image-arm64/spark-rotate.sh.

| Spark | start (UTC) | ORDER |
|---|---|---|
| spark-9773 (ssh spark1) | 2026-12-01T19:13:56Z | otelcol-ebpf-profiler/profiling bcc/set cilium/agent |
| spark-d5fe (ssh spark2) | 2026-12-01T19:13:59Z | tetragon/observer tracee/monitor katran |

Command (W=/home/yunwei37/kprog-arm64, ORDER as in the table), container kprog-arm64-timing-run16 on both:

    docker run -d --name kprog-arm64-timing-run16 --cpuset-cpus 15-19 --device /dev/kvm -v $W:$W -e ORDER="..." kprog-qemu-arm64:24.04 bash $W/spark-rotate.sh

Each rotate runs 3 x 180 s per arm, stats off then on, breadth first. Each Spark's progress.log has a `run 16 start` line before the first `start` line.

First log lines: spark-9773 `app_start otelcol-ebpf-profiler/profiling` and `measurement_start baseline`; spark-d5fe `app_start tetragon/observer` and `measurement_start baseline`.

Kept state on each Spark: root.before-run16-20261201 (the previous root, check 6's fourth root), Image.before-run16-20261201, older roots root.run* and Image.run*. Run 15's container kprog-arm64-timing-run15 on spark-d5fe is left as it was. Temporary files left: W/run16-root.tar.zst on both Sparks; /var/tmp/kprog-tmp/run16-root.tar, run16-root.tar.zst and run16-batches/ in the Workspace.
