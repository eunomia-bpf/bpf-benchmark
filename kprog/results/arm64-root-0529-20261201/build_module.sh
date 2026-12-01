#!/bin/bash
# Build the ported arm64 native-lab module (port_module.py) as an external module against the one kernel's arm64
# build directory, with the same invocation as kprog/perf/one-image-arm64/Makefile target `module`.
# Usage: build_module.sh SRC_DIR OUT_DIR
set -eu
SRC=$1; OUT=$2
KDIR=/workspaces/.agent-state/kprog-ck/build-arm64
M=$OUT/module-src
rm -rf "$OUT"; install -d "$M" "$OUT/build"
cp "$SRC/module/arm64/bpf_arm64_native_lab.c" "$M/"
printf 'obj-m += bpf_arm64_native_lab.o\n' > "$M/Kbuild"
make -C "$KDIR" M="$M" MO="$OUT/build" ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- modules
modinfo "$OUT/build/bpf_arm64_native_lab.ko" | head -12
sha256sum "$OUT/build/bpf_arm64_native_lab.ko"
