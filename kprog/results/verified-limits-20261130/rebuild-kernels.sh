#!/bin/bash
# Coordinator 2026-11-30T02:11Z A/B: replace canonical verification builds.
set -euo pipefail
cd /workspaces/repository
output=/workspaces/kprog-raw/perf/verified-limits-20261130/rebuild-0211
install -d "$output" /var/tmp/kprog-tmp/perf/kernel-tmp
export TMPDIR=/var/tmp/kprog-tmp/perf/kernel-tmp
exec 9>/workspaces/.agent-state/kprog-lanes/locks/image
flock -n -x 9
date -u +%FT%TZ > "$output/started"
trap 'status=$?; printf "%s\n" "$status" > "$output/exit-code"; date -u +%FT%TZ > "$output/finished"' EXIT
git rev-parse HEAD > "$output/source-commit"
git -C vendor/linux-framework rev-parse HEAD > "$output/kernel-commit"
rg '^#define (BPF_COMPLEXITY_LIMIT_INSNS|MAX_BPF_STACK|BPF_COMPLEXITY_LIMIT_JMP_SEQ)[[:space:]]' \
    vendor/linux-framework/include/linux/bpf.h vendor/linux-framework/include/linux/filter.h \
    vendor/linux-framework/kernel/bpf/verifier.c \
    > "$output/limits.txt"
for arch in x86 arm64; do
    date -u +%FT%TZ > "$output/$arch-started"
    entry=kprog/perf/one-image
    if [ "$arch" = arm64 ]; then entry="$entry-arm64"; fi
    make -C "$entry" kernel JOBS=3 \
        > "$output/$arch-kernel.log" 2>&1
    # The verified module and the ordinary image's native module are distinct
    # products, each replaced in its existing canonical output directory.
    base=/workspaces/.agent-state/kprog-ck
    cross=()
    verified="$base/verified-module"
    if [ "$arch" = arm64 ]; then
        cross=(ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu-)
        verified="$verified/arm64"
    fi
    make -C kprog/stock-path/module KDIR="$base/build-$arch" MO="$verified" "${cross[@]}" \
        > "$output/$arch-verified-module.log" 2>&1
    make -C "$base/build-$arch" M=/workspaces/repository/kprog/perf/direct-native \
        MO="/workspaces/repository/kinsn/module/$arch/build" "${cross[@]}" modules \
        > "$output/$arch-image-module.log" 2>&1
    date -u +%FT%TZ > "$output/$arch-finished"
done
