#!/bin/bash
set -euo pipefail
output=${1:?output required}
install -d "$output"
date -u +%FT%TZ > "$output/started"
exec > "$output/setup.log" 2>&1
mkdir -p /sys/fs/bpf
mount -t bpf bpf /sys/fs/bpf
insmod /workspaces/.agent-state/kprog-ck/verified-module/bpf_x86_native_lab.ko
ulimit -l unlimited
status=0
python3 /workspaces/repository/kprog/results/five-step-selftests-20261130/submit.py \
    --table /workspaces/.agent-state/kprog-ck/kernel-native-selftests \
    --out "$output" > "$output/submission.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$output/exit-code"
dmesg > "$output/dmesg"
date -u +%FT%TZ > "$output/finished"
exit "$status"
