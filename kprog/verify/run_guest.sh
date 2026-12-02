#!/bin/sh
# usage: [REQ=requests.tsv INNER=inner-shapes-dir] run_guest.sh WORKERS [GEN_DIR OUT_DIR]  (default gen/ and verdicts/ under the run directory)
#   (x86 guest on the kprog kernel, 4 vCPU, 16 GB, host CPUs 8-11)
# Loads the native-lab module of the kprog base, mounts debugfs (the loader reads map addresses from it), runs verify_guest.py.
V=/workspaces/kprog-raw/verify-separate-20261201
K=/workspaces/.agent-state/kprog-ck
REQ=${REQ:-$V/requests.tsv}
GEN=${2:-$V/gen}; OUT=${3:-$V/verdicts}; INNER=${INNER:-$V/inner}
exec taskset -c ${CPUS:-8-11} vng --run $K/build-x86/arch/x86/boot/bzImage --cpus ${VCPUS:-4} --memory ${MEM:-16G} --user root --rwdir $OUT --exec \
  "mount -t debugfs none /sys/kernel/debug; insmod $K/verified-module/bpf_x86_native_lab.ko; python3 -I /workspaces/repository/kprog/verify/verify_guest.py $REQ $GEN $OUT $1 $INNER"
