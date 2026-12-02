#!/bin/bash
set -eu
cd /workspaces/repository
V=/workspaces/kprog-raw/verify-arm64-20261202
X=.cache/aarch64-sysroot/usr/lib/aarch64-linux-gnu
Y=.cache/sysroots/arm64-llvm15/usr/lib/aarch64-linux-gnu
aarch64-linux-gnu-g++ -std=c++20 -O2 -I kprog -I runner/build-arm64-llvmbpf/vendor/libbpf/prefix/include -I vendor/libbpf/include -I vendor/libbpf/include/uapi kprog/verify/verify_b.cpp runner/build-arm64-llvmbpf/native_loader/libnative_loader.a runner/build-arm64-llvmbpf/vendor/libbpf/pic-obj/libbpf.a -L$X -L$Y -Wl,-rpath-link,$X -Wl,-rpath-link,$Y -Wl,--wrap=bpf_prog_load $X/libelf.so $X/libz.so -ldl -o $V/bin/verify-b-stats
sha256sum $V/bin/verify-b-stats
