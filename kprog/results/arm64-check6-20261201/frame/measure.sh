#!/bin/sh
# usage: measure.sh <post-dir name> <corpus run dir> <label>   -> prints frame (largest r10 - N) of B
# Recompiles the request's recorded trusted_arm64.bpf.c against the header in this checkout.
set -e
R=/workspaces/repository
post=$1; run=$2; label=$3
src=$R/corpus/results/$run/details/shim-logs/kprog-verdicts/$post/generated/trusted_arm64.bpf.c
out=/var/tmp/kprog-tmp/frame/$label/$post; mkdir -p $out
sed "s#/artifacts/user/native-bpf/arm64/kprog-service/kprog/arm64/#$R/kprog/arm64/#" $src > $out/b.c
CC=$R/kprog/stock-path/bin/clang
F="-w -g -O2 -mcpu=v4 -target bpf -mllvm -bpf-stack-size=4096 -D__TARGET_ARCH_arm64 -I $R/vendor/libbpf/include/uapi -I $R/vendor/libbpf/src -I /usr/include/aarch64-linux-gnu"
$CC $F -emit-llvm -c $out/b.c -o $out/f.bc
/workspaces/.agent-state/kprog-ck/verified-compiler/packet-bounds $out/f.bc -o $out/p.bc --stack-arena union.anon >/dev/null 2>&1
$CC $F -c $out/p.bc -o $out/b.o
f=$(llvm-objdump-18 -d $out/b.o | grep -o 'r10 - [0-9a-fx]*' | sed 's/r10 - //' | while read x; do printf '%d\n' $x; done | sort -n | tail -1)
rm -f $out/*.bc
echo "$post $label frame ${f:-0}"
