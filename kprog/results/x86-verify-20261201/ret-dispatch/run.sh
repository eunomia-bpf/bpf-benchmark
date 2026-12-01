#!/bin/bash
# usage: run.sh <label> <app: gk|rk> [extra docker args...]
L=$1; A=$2; shift 2
X=/var/tmp/kprog-tmp/x86verify/gen
case $A in gk) SYM=generic_kprobe_actions;; rk) SYM=generic_retkprobe_actions;; esac
rm -rf $X/out/$L-$A; mkdir -p $X/out/$L-$A
docker run --rm "$@" -v $X:/gen --entrypoint python3 bpf-benchmark/kprog:current /opt/bpf-benchmark/native-bpf/x86_64/kprog-service/kprog/trusted_service.py generate-post 1 /gen/in/$A.native.o $SYM /gen/in/$A.metadata.json /gen/out/$L-$A/generated /usr/local/bin/native-link /tmp/cache-$L-$A > $X/out/$L-$A.log 2>&1
echo rc=$?
