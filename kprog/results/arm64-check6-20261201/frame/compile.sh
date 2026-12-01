#!/bin/sh
# usage: compile.sh <out dir containing b.c>   -> prints the frame (largest r10 - N) of the compiled B
set -e
R=/workspaces/repository; out=$1
CC=$R/kprog/stock-path/bin/clang
F="-w -g -O2 -mcpu=v4 -target bpf -mllvm -bpf-stack-size=4096 -D__TARGET_ARCH_arm64 -I $R/vendor/libbpf/include/uapi -I $R/vendor/libbpf/src -I /usr/include/aarch64-linux-gnu"
$CC $F -emit-llvm -c $out/b.c -o $out/f.bc
/workspaces/.agent-state/kprog-ck/verified-compiler/packet-bounds $out/f.bc -o $out/p.bc --stack-arena union.anon >/dev/null 2>&1
$CC $F -c $out/p.bc -o $out/b.o
f=$(llvm-objdump-18 -d $out/b.o | grep -o 'r10 - [0-9a-fx]*' | sed 's/r10 - //' | while read x; do printf '%d\n' $x; done | sort -n | tail -1)
rm -f $out/*.bc
echo "$(basename $out) frame ${f:-0}"
