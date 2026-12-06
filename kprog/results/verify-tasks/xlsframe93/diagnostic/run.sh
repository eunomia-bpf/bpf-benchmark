#!/bin/bash
R=/workspaces/kprog-raw/xlsframe93/diagnostic
K=/workspaces/.agent-state/kprog-ck
O=/workspaces/kprog-raw/xlsframe92
printf '%s\n' "$(date -u +%FT%TZ)" > "$R/start.utc"
taskset -c 8-11 vng --run "$K/build-x86/arch/x86/boot/bzImage" --cpus 4 --memory 16G --user root --rwdir "$R" --exec "mount -t debugfs none /sys/kernel/debug; insmod $K/verified-module/bpf_x86_native_lab.ko; export LD_PRELOAD=/workspaces/kprog-raw/xlsframe13/diagnostic/state_log.so STATE_LOG_FILE=$R/full-state.log; python3 -I /workspaces/repository/kprog/verify/verify_guest.py /workspaces/kprog-raw/xlsframe72/requests.tsv $O/gen $R/verdicts 1 /workspaces/kprog-raw/xlsframe5/inner"
rc=$?; echo "$rc" > "$R/exit"; date -u +%FT%TZ > "$R/end.utc"

if [ "$rc" -eq 0 ] && [ -f "$R/full-state.log" ]; then python3 "$R/analyze.py" > "$R/analyze.log" 2>&1 < /dev/null; echo $? > "$R/analyze.exit"; fi

if [ -s "$R/histogram.json" ] && [ $(stat -c %s "$R/full-state.log") -gt 104857600 ]; then gzip "$R/full-state.log"; fi
