# ARM verified-path handoff — 05:22Z repair packaged

Verification only; x86 performance reference remains `d29537538491`.
The ARM byte arena and local pointer representatives are implemented. The
1024-byte fixture compiles to ARM B with a private `.bss.kprog_stack` arena;
its deepest explicit R10 access is 144 bytes. Host oracles passed 20/25
checks. Actual ARM verdicts and execution belong to Spark KVM.

Preparation entry:

```sh
make -f kprog/results/arm64-offstack-20261130/Makefile OUTPUT=/workspaces/kprog-raw/perf/arm64-offstack-20261130/handoff-$(date -u +%Y%m%dT%H%M%SZ) runtime
```

The finite job takes the coordinator-authorized image-arm64 EX lock (shared image lock returns with timing), rebuilds only ARM verification
loader products, updates the sole `.cache/qemu-arm64-root` in place, then
assembles a COPY-only layer into the existing ARM image tag and replaces its
existing image tar. Native application P and its compile flags are reused.
Root raw data stays in place. It launches zero ARM guests on the x86 host.
The 05:30 detached package produced the image/export/root below. Its original controller ended status1 only because retiring the old image returned No such image. Independent identity/layer/digest and all295 payload comparisons passed; old-image absence was confirmed. `runtime-handoff-completion.json` records finalization as ready-for-Spark-KVM/status0 while retaining that original failure unchanged.
Image `sha256:973c3d94781a6c1999ffb156448106066eba829a2e1de3591bd4bcdfdea31203`; export SHA256 `ad2ba78cae65b3461e5c83c09add6d76e900f6783f240fdf3197e266ffc82ed3`, 719087104 bytes.
Canonical export is a symlink to `/var/tmp/kprog-tmp/perf/arm64-runner-runtime.image.tar`; transfer it before the container restarts.
The first disk-full attempt is preserved as `kprog/results/arm64-offstack-20261130/runtime-first-failure`.
Read `/workspaces/kprog-raw/perf/arm64-offstack-20261130/handoff-20261130T053049Z/runtime/controller.json` for the retained original failure and `completion-after-absent-image.json` for the independently verified completion; do not relabel the original exit-code1 as0.

Files to transfer into each Spark's existing kprog directory (the same `$W`
whose `root` and `Image` served run 12):

- `/workspaces/.agent-state/kprog-ck/build-arm64/arch/arm64/boot/Image` replaces `$W/Image`.
- `.cache/qemu-arm64-root/`, restricted to the relative files in
  `/workspaces/kprog-raw/perf/arm64-offstack-20261130/handoff-20261130T053049Z/runtime/payloads.txt`,
  updates `$W/root/` in place. This list includes the registered module,
  ARM loader/shared library/linker, verification Python/C headers, pyelftools,
  `qemu-verify-init` and the plain-sh Spark entry. Existing Spark raw outputs stay.
- `.cache/container-images/arm64-runner-runtime.image.tar` is the matching
  image export; replace the Spark's current ARM image archive/tag if keeping
  that deployment artifact there. KVM execution below uses its existing root.

For example, with the coordinator's existing `$SPARK` and `$W` values:

```sh
rsync -a --inplace --files-from=/workspaces/kprog-raw/perf/arm64-offstack-20261130/handoff-20261130T053049Z/runtime/payloads.txt \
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
  sh "$W/root/workspaces/repository/kprog/results/arm64-offstack-20261130/spark-verify.sh" \
  "$W" 'otelcol-ebpf-profiler/profiling bcc/set cilium/agent'
```

On spark-d5fe use the same command with
the second argument `tetragon/observer tracee/monitor katran`; spark-9773 takes the first three.
The existing Spark service restoration remains the coordinator's delivery step.

Collect `$W/root/perf-verify/` (per-app `service.tar.gz`, exit codes and logs),
`$W/root/workspaces/repository/corpus/results/`, `$W/logs/verified-*.log` and
`$W/root/qemu-verify-status`. Report each app's B-generated, stock-pass,
stock-fail/generation-fail and native-install outcomes separately. Application
exit status alone leaves the per-program verdict collection open.


05:22Z repair: init exports a fresh RUN_TOKEN for each app using the existing Make token formula. Output directories include it, preserving earlier outputs even when the guest clock starts in 1970. An EXIT/signal handler records status and requests poweroff; PID 1 stays alive if asynchronous SysRq shutdown has not completed. The Spark container calls plain sh and needs no make. These are verification entry repairs; benchmark sources/settings and native P remain unchanged.

Kernel identity: canonical `build-arm64/arch/arm64/boot/Image` is 42609152 bytes, SHA256 `0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265`. Its embedded BTF equals canonical vmlinux: 126256 types, 56411 FUNC entries, all FUNC identifiers valid. The Spark log's invalid FUNC126272 lies beyond this type count, while progress.log reports kernel065adde5. `btf-before-handoff.json` records the GCC13.3/pahole1.25/DWARF4 identity. The received Spark Image must be identified and compared with this source before attributing the error to a toolchain or rebuilding. Run `sha256sum "$W/Image"` after transfer and retain that receipt with the console log. No toolchain/config/kernel-code change has been made on the strength of the mismatched log.
