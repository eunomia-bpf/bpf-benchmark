# arm64 Spark KVM timing run 19, 2026-12-02

Guest root: root i-prev2, /workspaces/kprog-raw/arm64-root-i-prev2-20261202,
receipt kprog/results/arm64-root-i-prev2-20261202/README.md, commit 6fce2d0251.
The four application directories replace root i's directories; BCC, Tracee and the remaining root stay at root i.
W=/home/yunwei37/kprog-arm64 on both Sparks.

## Staging and checks

The transfer archive run19-iprev2.tar.zst contained cilium, katran, otelcol-ebpf-profiler and tetragon
under artifacts/user/native-bpf/arm64. Size 86890821 bytes; MD5 994dbce652faf10744be7bea843249f9.
Both Sparks passed md5sum -c. Transfer used a temporary Workspace HTTP server at 10.42.1.26:8765.
The server was stopped and the archive deleted from both Sparks and the Workspace after transfer.

Before staging, both Sparks had no running kprog container or QEMU process, and progress.log ended in done.
The four root i directories moved to W/replaced-run17-native-bpf-20261202, which did not exist beforehand.
Before replacement, diff -r -q of the complete native-bpf/arm64 tree against W/root.run17-20261201 was equal.
The root i copy and the moved directories are retained.

On each Spark, SHA256 checks against the root i-prev2 root-after.sha256 receipt passed for
105/105 files in the four directories and 119/119 files in all of native-bpf/arm64.
Lists and outputs remain at W/run19-{check,all}.sha256 and W/run19-{four,all}-check.log.
W/Image MD5 is 065adde5e59bd2c7e5849a33265ac514 on both Sparks.
spark-rotate.sh SHA256 is 947affbcabce20df44529161e85325caa9f04e84131df2084803ce6c6850fb03 on both.
The runner is unchanged. Staging completed 10:05:38Z on spark-9773 and 10:05:49Z on spark-d5fe.

DeepSeek remains in spark-manage services/models/kustomization.yaml's pause list.
The live deepseek41-flash Deployment has zero replicas; no model ports listen on either Spark.

## Start

Each progress.log receives this run marker before the first phase start:

    2026-12-02T10:06:33Z run 19 start root i-prev2 receipt commit 6fce2d0251

| Spark | ORDER | container |
|---|---|---|
| spark-9773 (ssh spark1) | otelcol-ebpf-profiler/profiling cilium/agent | kprog-arm64-timing-run19 |
| spark-d5fe (ssh spark2) | tetragon/observer katran | kprog-arm64-timing-run19 |

Command on each Spark, with the ORDER above:

    sudo docker run -d --name kprog-arm64-timing-run19 --cpuset-cpus 15-19 --device /dev/kvm -v $W:$W -e ORDER="..." kprog-qemu-arm64:24.04 bash $W/spark-rotate.sh

This staging and start record is committed before starting the containers.

Containers started after staging commit e86d3cab5338ebde65561e4366b87e105b0d77da was pushed:

| Spark | container start UTC | first phase |
|---|---|---|
| spark-9773 | 2026-12-02T10:06:50.187362672Z | otelcol-ebpf-profiler/profiling stats=0 |
| spark-d5fe | 2026-12-02T10:06:52.325457618Z | tetragon/observer stats=0 |

Docker inspect reported running and cpuset 15-19 for both containers.

## Outcome

All eight phases finished with rc=0 and app status ok. The final progress.log entries are
done at 2026-12-02T11:46:08Z on spark-9773 and 2026-12-02T11:47:19Z on spark-d5fe.
The containers exited 0 at 11:46:08.94795976Z and 11:47:19.920537193Z respectively.

spark1/ and spark2/ retain each host's four phase logs, four per-application JSON files
(two apps, stats off and stats on), progress logs, input-check lists and outputs,
container state, Image MD5, runner SHA256 and the per-call script/output.
The per-call table and run 17 / May-June references are in numbers.md.

Transfer archive SHA256 matched on the source Spark and in the Workspace:

- spark1: 477610146da44da5c64c93a618d480e7e8a5dd0e6aa6bfc71ecce73a5fa7a525
- spark2: b6d937e2e060978ef32d544cb4e14a7457e227766ac877bb8055fc85b361472b

The raw phase logs and source run directories remain on both Sparks.

## Root i restored

After result commit 4d89550b55dfead84c353481aecaa40200c80630 was pushed,
root i was restored on spark-9773 at 2026-12-02T11:52:43Z and on spark-d5fe at 11:52:47Z.
On each host, the four i-prev2 directories moved to W/replaced-run19-native-bpf-20261202
and the four root i directories moved back from W/replaced-run17-native-bpf-20261202.
The now-empty replaced-run17-native-bpf-20261202 directory was removed.

diff -r -q of the complete W/root/artifacts/user/native-bpf/arm64 tree against
W/root.run17-20261201/artifacts/user/native-bpf/arm64 was equal on both Sparks.
Both containers remained exited 0; no kprog container or QEMU was active before restoration.
The restoration logs are retained as spark1/restore.log and spark2/restore.log.
