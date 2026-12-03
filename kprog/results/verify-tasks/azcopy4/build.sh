#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-azcopy4
R=/workspaces/kprog-raw/azcopy4
M=/workspaces/repository
X=$M/.cache/aarch64-sysroot/usr/lib/aarch64-linux-gnu
Y=$M/.cache/sysroots/arm64-llvm15/usr/lib/aarch64-linux-gnu
taskset -c 8-9 aarch64-linux-gnu-g++ -std=c++20 -O2 -I kprog -I $M/runner/build-arm64-llvmbpf/vendor/libbpf/prefix/include -I vendor/libbpf/include -I vendor/libbpf/include/uapi kprog/verify/verify_b.cpp $M/runner/build-arm64-llvmbpf/native_loader/libnative_loader.a $M/runner/build-arm64-llvmbpf/vendor/libbpf/pic-obj/libbpf.a -L$X -L$Y -Wl,-rpath-link,$X -Wl,-rpath-link,$Y -Wl,--wrap=bpf_prog_load $X/libelf.so $X/libz.so -ldl -o $R/bin/verify-b
sha256sum kprog/verify/verify_b.cpp $R/bin/verify-b $M/runner/build-arm64-llvmbpf/native_loader/libnative_loader.a $M/runner/build-arm64-llvmbpf/vendor/libbpf/pic-obj/libbpf.a > $R/build-identity.txt
printf '0\n' > $R/build.rc
