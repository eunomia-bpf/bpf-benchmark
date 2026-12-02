# arm64 Spark KVM timing run 18, 2026-12-02

- Guest root: root i-prev (`/workspaces/kprog-raw/arm64-root-i-prev-20261202`, receipt kprog/results/arm64-root-i-prev-20261202/README.md, commit bf83bfe50e). Against run 17 (root i) only the native P of four apps differs: `artifacts/user/native-bpf/arm64/{cilium,katran,otelcol-ebpf-profiler,tetragon}` (105 files in the four directories, 103 of them differ from root i). Everything else in W/root is root i's, as in run 17. W/Image unchanged, md5 065adde5e59bd2c7e5849a33265ac514 on both Sparks.
- Staging: tar+zstd of the four directories (run18-iprev.tar.zst, 30518192 bytes, md5 fa795cdc16b742a35d6ab061992a6b76) over HTTP from a temporary python http.server in the Workspace pod (10.42.1.22:8765, stopped afterwards). md5 equal on both Sparks. The archive was deleted on both Sparks and in the Workspace (/var/tmp/kprog-tmp/run18 keeps run18-iprev.md5, the receipt sha256 list and http.log).
- Before the change, on each Spark: no container and no qemu running, `done` in progress.log. W/root copied with `sudo cp -a` to W/root.run17-20261201 (kept). The four old directories were moved (not deleted) to W/replaced-run17-native-bpf-20261201/.
- sha256 check on each Spark against receipt/native-bpf-arm64.sha256 (119 entries, path then hash; columns swapped for sha256sum -c): the 105 files of the four apps 105 OK; all 119 files under native-bpf/arm64 119 OK. Check lists: W/run18-check.sha256, W/run18-all.sha256.

| Spark | start (UTC) | ORDER |
|---|---|---|
| spark-9773 (ssh spark1) | 2026-12-02T02:17:52Z | otelcol-ebpf-profiler/profiling cilium/agent |
| spark-d5fe (ssh spark2) | 2026-12-02T02:19:24Z | tetragon/observer katran |

Command (W=/home/yunwei37/kprog-arm64), container kprog-arm64-timing-run18 on both:

    sudo docker run -d --name kprog-arm64-timing-run18 --cpuset-cpus 15-19 --device /dev/kvm -v $W:$W -e ORDER="..." kprog-qemu-arm64:24.04 bash $W/spark-rotate.sh

Each progress.log has a `run 18 start` line (root i-prev, receipt commit bf83bfe50e, the four apps) before the first `start` line. First log lines: spark-9773 `app_start otelcol-ebpf-profiler/profiling`, `measurement_start baseline`; spark-d5fe `app_start tetragon/observer`, `measurement_start baseline`.
