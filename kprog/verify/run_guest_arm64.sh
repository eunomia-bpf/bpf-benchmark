#!/bin/sh
# usage: [REQ=requests.tsv INNER=inner-shapes-dir VERIFY_B=arm64-binary CPUS=8-11 VCPUS=4 MEM=4G] run_guest_arm64.sh WORKERS GEN_DIR OUT_DIR
# INNER defaults to OUT_DIR/inner, resolved from each request's recorded application maps.
#   (arm64 guest of the kprog arm64 kernel under qemu-system-aarch64 TCG; root = .cache/qemu-arm64-root read-only over 9p,
#    /workspaces shared read-write; several guests may run at once, each with its own OUT_DIR)
# The guest init (/verify-init of the root) mounts the filesystems, loads the arm64 native-lab module and runs the job script written here.
K=/workspaces/.agent-state/kprog-ck
Q=/workspaces/repository/.cache/qemu-arm64-root
V=/workspaces/kprog-raw/verify-arm64-20261202
REQ=${REQ:-$V/requests.tsv}; VERIFY_B=${VERIFY_B:-$V/bin/verify-b}
GEN=$2; OUT=$3
if [ -z "${INNER:-}" ]; then
  INNER=$OUT/inner
  python3 "$(dirname "$0")/inner_shapes.py" "$REQ" "$INNER" || exit 1
fi
JOB=$OUT.$(basename $REQ .tsv).job.sh
cmp -s "$(dirname "$0")/verify-init-arm64" $Q/verify-init || install -m 755 "$(dirname "$0")/verify-init-arm64" $Q/verify-init
install -d "$OUT"
cat > "$JOB" <<JOBEOF
export ARCH=arm64 VERIFY_B=$VERIFY_B
python3 -I /workspaces/repository/kprog/verify/verify_guest.py $REQ $GEN $OUT $1 $INNER
JOBEOF
exec taskset -c ${CPUS:-8-11} qemu-system-aarch64 -M virt -accel tcg,thread=multi -cpu max -smp ${VCPUS:-4} -m ${MEM:-4G} -nographic -no-reboot \
  -kernel $K/build-arm64/arch/arm64/boot/Image \
  -fsdev local,id=rootfs,path=$Q,security_model=none,multidevs=remap,readonly=on \
  -device virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root \
  -fsdev local,id=ws,path=/workspaces,security_model=none,multidevs=remap \
  -device virtio-9p-device,fsdev=ws,mount_tag=ws \
  -append "console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any ro init=/verify-init loglevel=4 panic=30 oops=panic raid=noautodetect verifyjob=$JOB"
