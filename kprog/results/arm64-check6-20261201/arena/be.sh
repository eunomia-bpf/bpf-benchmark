#!/bin/sh
# usage: be.sh prefix  (runs packet-bounds + backend on prefix.fe.bc)
R=/workspaces/repository
F="-w -g -O2 -mcpu=v4 -target bpf -mllvm -bpf-stack-size=4096 -D__TARGET_ARCH_arm64"
./pb $1.fe.bc -o $1.bd.bc --stack-arena union.anon 2> $1.pb.log || exit 1
$R/kprog/stock-path/bin/clang $F -c $1.bd.bc -o $1.o || exit 1
