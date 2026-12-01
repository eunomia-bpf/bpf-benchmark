#!/bin/sh
# usage: fe.sh in.c out_prefix
R=/workspaces/repository
C=$R/kprog/stock-path/bin/clang
F="-w -g -O2 -mcpu=v4 -target bpf -mllvm -bpf-stack-size=4096 -D__TARGET_ARCH_arm64 -I $R/vendor/libbpf/include/uapi -I $R/vendor/libbpf/src -I /usr/include/aarch64-linux-gnu"
$C $F -emit-llvm -c $1 -o $2.fe.bc || exit 1
