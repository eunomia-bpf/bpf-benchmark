#!/bin/bash
set -euo pipefail
cd /workspaces/repository
flags=()
if grep -q '__wrap_bpf_prog_load' kprog/verify/verify_b.cpp; then flags+=(-Wl,--wrap=bpf_prog_load); fi
taskset -c 14,15 g++ -std=c++17 -O2 -I kprog -I vendor/libbpf/src -I vendor/libbpf/include/uapi kprog/verify/verify_b.cpp runner/build-llvmbpf/native_loader/libnative_loader.a runner/build-llvmbpf/vendor/libbpf/pic-obj/libbpf.a -lelf -lz -ldl "${flags[@]}" -o /workspaces/kprog-raw/verify-separate-20261201/bin/verify-b
