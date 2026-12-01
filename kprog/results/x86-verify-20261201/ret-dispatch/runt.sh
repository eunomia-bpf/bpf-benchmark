#!/bin/bash
# usage: runt.sh <label> <native name> [docker args]  (entry neg_entry, kprobe, no maps)
L=$1; N=$2; shift 2
X=/var/tmp/kprog-tmp/x86verify/gen
rm -rf $X/out/$L; mkdir -p $X/out/$L
docker run --rm "$@" -v $X:/gen --entrypoint python3 bpf-benchmark/kprog:current /opt/bpf-benchmark/native-bpf/x86_64/kprog-service/kprog/trusted_service.py generate-post 1 /gen/in/$N.native.o neg_entry /gen/in/neg.metadata.json /gen/out/$L/generated /usr/local/bin/native-link /tmp/c-$L > $X/out/$L.log 2>&1
python3 - $X/out/$L.log <<'P'
import sys,json
t=open(sys.argv[1]).read().strip().splitlines()[-1]
try:
    d=json.loads(t);print(d['cache'],d['error'][-600:])
except Exception: print(t[-300:])
P
