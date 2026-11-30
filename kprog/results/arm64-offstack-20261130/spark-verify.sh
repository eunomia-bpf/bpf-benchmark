#!/bin/sh
# Verification-only Spark entry; the tooling container needs no make.
set -eu
spark_dir=${1:?existing Spark kprog directory required}
apps=${2:-otelcol-ebpf-profiler/profiling bcc/set cilium/agent tetragon/observer tracee/monitor katran}
mkdir -p "$spark_dir/logs"
printf '%s\n' "$apps" > "$spark_dir/root/qemu-verify-apps"
: > "$spark_dir/root/qemu-verify-status"
log="$spark_dir/logs/verified-$(date -u +%Y%m%dT%H%M%SZ)-$$.log"
qemu-system-aarch64 -M virt,gic-version=host -accel kvm -cpu host -smp 4 -m 8G \
    -nographic -no-reboot -kernel "$spark_dir/Image" \
    -fsdev local,id=rootfs,path="$spark_dir/root",security_model=none,multidevs=remap \
    -device virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root \
    -append 'console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any rw init=/qemu-verify-init loglevel=4 panic=30 oops=panic raid=noautodetect' \
    < /dev/null > "$log" 2>&1
printf 'console=%s\n' "$log"
test "$(cat "$spark_dir/root/qemu-verify-status")" = 0
