#!/bin/bash
set -u
R=/workspaces/kprog-raw/xlsframe99/diagnostic
K=/workspaces/.agent-state/kprog-ck
date -u +%FT%TZ > "$R/start.utc"
taskset -c 8-11 vng --run "$K/build-x86/arch/x86/boot/bzImage" --cpus 4 --memory 16G --user root --rwdir "$R" --exec "insmod $K/verified-module/bpf_x86_native_lab.ko; $R/visits $R/visits.bpf.o $R/complete-counts.tsv /bin/bash $R/guest.sh" < /dev/null
rc=$?; echo "$rc" > "$R/exit"; date -u +%FT%TZ > "$R/end.utc"
if [ -s "$R/complete-counts.tsv" ]; then gzip "$R/complete-counts.tsv"; fi
