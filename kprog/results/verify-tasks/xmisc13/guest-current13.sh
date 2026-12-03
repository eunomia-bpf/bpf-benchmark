#!/bin/bash
R=/workspaces/kprog-raw/xmisc12
O=$R/current13-verdicts
mkdir -p "$O"
mount -t debugfs none /sys/kernel/debug 2>/dev/null || true
insmod /workspaces/.agent-state/kprog-ck/verified-module/bpf_x86_native_lab.ko
cat /proc/meminfo > "$O/meminfo-before.txt"
dmesg > "$O/dmesg-before.txt"
(while :; do date -u +%FT%TZ; grep -E 'MemAvailable|MemFree|Slab|SUnreclaim' /proc/meminfo; ps -eo pid,ppid,rss,comm | grep -E 'verify-b|python3'; sleep 2; done) > "$O/memory-samples.txt" 2>&1 &
MON=$!
python3 -I /workspaces/repository/kprog/verify/verify_guest.py "$R/current13-changed.tsv" "$R/current13-gen" "$O" 1 /workspaces/kprog-raw/verify-baseline-20261202/inner
RC=$?
kill "$MON"; wait "$MON" 2>/dev/null || true
dmesg > "$O/dmesg-after.txt"
cat /proc/meminfo > "$O/meminfo-after.txt"
echo "$RC" > "$O/guest-rc.txt"
