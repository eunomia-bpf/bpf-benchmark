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

## Outcome (recorded 2026-12-02T08:2xZ by the coordinator)

All eight phases ended in a guest kernel oops right after the baseline measurement; no post-REJIT number exists for run 18. Each phase log has `app_start`, `measurement_start baseline`, `measurement_done baseline ok`, `rejit_skipped`, then the oops and `Rebooting in 30 seconds..`. The logs are copied into logs/ (from W/logs on each Spark).

| Spark | phase log | guest uptime | pc | lr |
|---|---|---:|---|---|
| spark-9773 | 20261202T021752Z-otelcol-ebpf-profiler_profiling-stats0.log | 736.15 s | 0x1 | bpf_prog_59f4a931744dcdc6_read_task_struc+0x60/0x3378 |
| spark-9773 | 20261202T023040Z-cilium_agent-stats0.log | 745.46 s | 0x1 | bpf_prog_59f4a931744dcdc6_cil_xdp_entry+0xcc/0x3f0 |
| spark-9773 | 20261202T024335Z-otelcol-ebpf-profiler_profiling-stats1.log | 735.23 s | 0x1 | bpf_prog_59f4a931744dcdc6_read_task_struc+0x60/0x3378 |
| spark-9773 | 20261202T025622Z-cilium_agent-stats1.log | 744.33 s | 0x1 | bpf_prog_59f4a931744dcdc6_cil_xdp_entry+0xcc/0x3f0 |
| spark-d5fe | 20261202T021924Z-tetragon_observer-stats0.log | 742.57 s | 0xe | bpf_prog_59f4a931744dcdc6_event_exit_acct+0x54/0x3e8 |
| spark-d5fe | 20261202T023217Z-katran-stats0.log | 757.53 s | 0x1 | bpf_prog_59f4a931744dcdc6_balancer_ingres+0x88/0x1f08 |
| spark-d5fe | 20261202T024525Z-tetragon_observer-stats1.log | 742.85 s | 0xe | bpf_prog_59f4a931744dcdc6_event_exit_acct+0x54/0x3e8 |
| spark-d5fe | 20261202T025818Z-katran-stats1.log | 757.44 s | 0x1 | bpf_prog_59f4a931744dcdc6_balancer_ingres+0x88/0x1f08 |

The oops line is `Internal error: SP/PC alignment exception: 000000008a000000 [#1] SMP`, the OTel trace runs through `bpf_trace_run2`; each log holds its full trace. progress.log: spark-9773 `done` 03:09:17Z, spark-d5fe `done` 03:11:26Z; container kprog-arm64-timing-run18 exited 0 on both.

After the run (2026-12-02T04:4xZ), on each Spark: the four directories of root i-prev moved to W/replaced-run18-native-bpf-20261202/ (kept), and root i's four directories moved back from W/replaced-run17-native-bpf-20261201/ (now empty and removed). `diff -r -q` of W/root/artifacts/user/native-bpf/arm64 against W/root.run17-20261201/artifacts/user/native-bpf/arm64: equal on both Sparks.
