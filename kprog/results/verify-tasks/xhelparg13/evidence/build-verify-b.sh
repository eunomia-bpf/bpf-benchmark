#!/bin/bash
set -eu
SOURCE_ROOT=${SOURCE_ROOT:-/workspaces/repository}
R=/workspaces/kprog-raw/xhelparg12
g++ -std=gnu++20 -O2 -I"$SOURCE_ROOT/kprog" -I/workspaces/repository/runner/build-llvmbpf/vendor/libbpf/prefix/include "$SOURCE_ROOT/kprog/verify/verify_b.cpp" /workspaces/repository/runner/build-llvmbpf/native_loader/libnative_loader.a /workspaces/repository/runner/build-llvmbpf/vendor/libbpf/pic-obj/libbpf.a -lelf -lz -ldl -Wl,--wrap=bpf_prog_load -o /var/tmp/kprog-tmp/xhelparg12-verify-b
cp /var/tmp/kprog-tmp/xhelparg12-verify-b "$R/metadata/verify-b"
