#!/bin/bash
set -euo pipefail
output=${1:?output directory required}
shift
tests=/workspaces/.agent-state/kprog-ck/kernel-selftests-x86
cd "$tests"
date -u +%FT%TZ > "$output/started"
uname -a > "$output/uname.txt"
exec > "$output/setup.log" 2>&1
mkdir -p /sys/fs/bpf
mount -t bpf bpf /sys/fs/bpf
ulimit -l unlimited
failed=0
for suite in "$@"; do
    status=0
    "./$suite" > "$output/$suite.log" 2>&1 || status=$?
    printf '%s\n' "$status" > "$output/$suite.exit-code"
    dmesg > "$output/$suite.dmesg"
    if [ "$status" -ne 0 ]; then failed=1; fi
done
date -u +%FT%TZ > "$output/finished"
exit "$failed"
