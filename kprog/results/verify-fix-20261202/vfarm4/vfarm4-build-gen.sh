#!/bin/bash
set -eu
V=/workspaces/kprog-raw/verify-arm64-20261202
S=$V/vfarm4-src
clang++-18 -O2 $(llvm-config-18 --cxxflags) "$S/kprog/x86/packet_bounds_ir.cpp" -o "$S/packet-bounds" $(llvm-config-18 --ldflags --system-libs --libs core irreader passes)
sha256sum "$S/packet-bounds" "$S/kprog/x86/packet_bounds_ir.cpp" "$V/bin/verify-b" /workspaces/repository/.cache/qemu-arm64-root/usr/local/bin/native-link > $V/vfarm4-binaries.sha256
export ARCH=arm64 KERNEL_BTF=$V/inputs/arm64-kernel-btf.bin
exec python3 -u "$S/kprog/verify/gen.py" "$V/requests.tsv" "$V/gen-head" /var/tmp/kprog-tmp/vfarm4/scratch 2
