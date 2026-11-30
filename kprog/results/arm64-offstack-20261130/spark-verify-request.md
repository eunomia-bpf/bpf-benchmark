# ARM verified-path handoff — ready 2026-11-30T04:51Z; coordinator 2026-11-30T03:16Z

Verification only; x86 performance reference remains `d29537538491`.
The ARM byte arena and local pointer representatives are implemented. The
1024-byte fixture compiles to ARM B with a private `.bss.kprog_stack` arena;
its deepest explicit R10 access is 144 bytes. Host oracles passed 20/25
checks. Actual ARM verdicts and execution belong to Spark KVM.

Preparation entry:

```sh
make -f kprog/results/arm64-offstack-20261130/Makefile OUTPUT=/workspaces/kprog-raw/perf/arm64-offstack-20261130/retry-0449 runtime
```

The finite job takes the coordinator-authorized image-arm64 EX lock (shared image lock returns with timing), rebuilds only ARM verification
loader products, updates the sole `.cache/qemu-arm64-root` in place, then
assembles a COPY-only layer into the existing ARM image tag and replaces its
existing image tar. Native application P and its compile flags are reused.
Root raw data stays in place. It launches zero ARM guests on the x86 host.
The retry completed with `status: 0`, `phase: ready-for-Spark-KVM`.
Image `sha256:d121b2b81550ce0f5a178ace8c481a68b4a29368e733e689c6af5036a4aec516`; export SHA256 `f040526d526cc502c42be00fcdf47099d2ff81ac1dbaee071c4991e27fd7cf17`, 719078912 bytes.
Canonical export is a symlink to `/var/tmp/kprog-tmp/perf/arm64-runner-runtime.image.tar`; transfer it before the container restarts.
The first disk-full attempt is preserved as `kprog/results/arm64-offstack-20261130/runtime-first-failure`.
Read `/workspaces/kprog-raw/perf/arm64-offstack-20261130/retry-0449/runtime/controller.json`,
`finished` and `exit-code`; `status: 0` identifies the completed package.

Files to transfer into each Spark's existing kprog directory (the same `$W`
whose `root` and `Image` served run 12):

- `/workspaces/.agent-state/kprog-ck/build-arm64/arch/arm64/boot/Image` replaces `$W/Image`.
- `.cache/qemu-arm64-root/`, restricted to the relative files in
  `/workspaces/kprog-raw/perf/arm64-offstack-20261130/retry-0449/runtime/payloads.txt`,
  updates `$W/root/` in place. This list includes the registered module,
  ARM loader/shared library/linker, verification Python/C headers, pyelftools,
  `qemu-verify-init` and the Spark Make entry. Existing Spark raw outputs stay.
- `.cache/container-images/arm64-runner-runtime.image.tar` is the matching
  image export; replace the Spark's current ARM image archive/tag if keeping
  that deployment artifact there. KVM execution below uses its existing root.

For example, with the coordinator's existing `$SPARK` and `$W` values:

```sh
rsync -a --inplace --files-from=/workspaces/kprog-raw/perf/arm64-offstack-20261130/retry-0449/runtime/payloads.txt \
  /workspaces/repository/.cache/qemu-arm64-root/ "$SPARK:$W/root/"
rsync -a --inplace /workspaces/.agent-state/kprog-ck/build-arm64/arch/arm64/boot/Image "$SPARK:$W/Image"
```

Run on each Spark in the same QEMU tooling container used by the coordinator.
The command selects KVM explicitly, host CPUs 15–19, four vCPUs and 8 GiB;
the existing verification wrapper uses its six-hour startup budget and one
10-second functional sample. These outputs supply acceptance counts.

```sh
docker run --rm --name kprog-arm64-verify --cpuset-cpus 15-19 --device /dev/kvm \
  -v "$W:$W" -w "$W" kprog-qemu-arm64:24.04 \
  make -f "$W/root/workspaces/repository/kprog/results/arm64-offstack-20261130/Spark.mk" \
  verify SPARK_DIR="$W" \
  'APPS=otelcol-ebpf-profiler/profiling bcc/set cilium/agent'
```

On spark-d5fe use the same command with
`APPS=tetragon/observer tracee/monitor katran`; spark-9773 takes the first three.
The existing Spark service restoration remains the coordinator's delivery step.

Collect `$W/root/perf-verify/` (per-app `service.tar.gz`, exit codes and logs),
`$W/root/workspaces/repository/corpus/results/`, `$W/logs/verified-*.log` and
`$W/root/qemu-verify-status`. Report each app's B-generated, stock-pass,
stock-fail/generation-fail and native-install outcomes separately. Application
exit status alone leaves the per-program verdict collection open.
