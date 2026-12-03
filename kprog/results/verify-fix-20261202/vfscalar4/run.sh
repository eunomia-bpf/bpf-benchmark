#!/bin/bash
set -euo pipefail
cd /workspaces/repository
R=/workspaces/kprog-raw/verify-fix-scalar4-20261202
S=${SOURCE_COPY:-/workspaces/kprog-raw/verify-fix-scalar3-20261202/src}
case "$1" in
build)
    git diff --quiet HEAD -- kprog/x86/packet_bounds_ir.cpp
    git rev-parse HEAD > "$R/source-commit.txt"
    taskset -c 8-15 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2
    cp runner/build-llvmbpf/native_loader/packet-bounds "$S/packet-bounds"
    sha256sum runner/build-llvmbpf/native_loader/packet-bounds "$S/packet-bounds" > "$R/compiler-sha256.txt"
    sha256sum kprog/x86/x86_sim_local_bpf.h "$S/kprog/x86/x86_sim_local_bpf.h" > "$R/header-sha256.txt"
    ;;
generate)
    taskset -c 8-15 python3 "$S/kprog/verify/gen.py" "$2" "$R/$3" "/var/tmp/kprog-tmp/vfscalar4/$3" 1 < /dev/null || { rc=$?; echo "generation exit $rc; loading completed requests" >&2; [ "$rc" -eq 1 ] || exit "$rc"; }
    ;;
verify)
    mkdir -p "$R/$4"
    REQ="$2" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS="$5" VCPUS=4 MEM=4G \
        sh kprog/verify/run_guest.sh 3 "$R/$3" "$R/$4" < /dev/null
    ;;
all)
    python3 kprog/results/verify-fix-20261202/vfscalar4/prepare.py < /dev/null
    bash "$0" generate "$R/missing.tsv" gen-all
    bash "$0" verify "$R/part0.tsv" gen-all v-all0 8-11 > "$R/v-all0.log" 2>&1 &
    p0=$!
    bash "$0" verify "$R/part1.tsv" gen-all v-all1 12-15 > "$R/v-all1.log" 2>&1 &
    p1=$!
    rc=0
    wait "$p0" || rc=$?
    wait "$p1" || rc=$?
    echo "$rc" > "$R/all.rc"
    exit "$rc"
    ;;
esac
