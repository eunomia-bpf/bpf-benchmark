#!/bin/bash
# Build the arm64 native P of the 2026-05/06 runs with that tree's own Makefile target `native-artifacts`:
# compile (clang-18, the Makefile's arm64 flags), proof step (native-link --mode proof, built from bd6fae74be),
# staging and manifests (write_native_manifest.py of bd6fae74be). Inputs outside vendor/bpf as in the checkout:
# vendor/repos and the arm64 app eBPF objects of vendor/build/arm64 (symlinks); the vmlinux headers of that
# commit are used as committed (the BTF file is made older than them).
# Usage: build_p.sh SRC_DIR HOST_NATIVE_LINK
set -eu
SRC=$1; NL=$2
R=/workspaces/repository
ln -sfn $R/vendor/repos $SRC/vendor/repos
install -d $SRC/vendor/build
ln -sfn $R/vendor/build/arm64 $SRC/vendor/build/arm64
btf=$SRC/../btf-older-than-sources; : > $btf; touch -d @0 $btf
sysroot=$R/.cache/aarch64-sysroot
inc="-I/usr/aarch64-linux-gnu/include -I$sysroot/usr/include -I$sysroot/usr/include/aarch64-linux-gnu"
exec taskset -c 12-19 make -j6 -C $SRC/vendor/bpf ROOT=$SRC ARCH=arm64 GOARCH=arm64 \
  KERNEL_RELEASE=6.15.11-061511-generic VMLINUX_BTF=$btf NATIVE_LINK=$NL \
  "NATIVE_SYS_INCLUDE_FLAGS=$inc" native-artifacts
