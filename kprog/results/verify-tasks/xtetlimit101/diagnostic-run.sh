#!/bin/bash
R=/workspaces/kprog-raw/xtetlimit101/diagnostic
K=/workspaces/.agent-state/kprog-ck
O=/workspaces/kprog-raw/xtetlimit100
date -u +%FT%TZ > "$R/start.utc"
taskset -c 12-19 vng --run "$K/build-x86/arch/x86/boot/bzImage" --cpus 3 --memory 16G --user root --rwdir "$R" --exec "insmod $K/verified-module/bpf_x86_native_lab.ko; export LD_PRELOAD=/workspaces/kprog-raw/xlsframe13/diagnostic/state_log.so STATE_LOG_FILE=$R/full-state.log; python3 -I /workspaces/repository/kprog/verify/verify_guest.py $R/requests.tsv $O/gen $R/verdicts 1 $O/inner"
rc=$?
echo "$rc" > "$R/exit"
date -u +%FT%TZ > "$R/end.utc"
if [ "$rc" -eq 0 ] && [ -f "$R/full-state.log" ]; then
 python3 "$R/analyze.py" > "$R/analyze.log" 2>&1 < /dev/null
 echo $? > "$R/analyze.exit"
fi
if [ -s "$R/histogram.json" ] && [ -f "$R/full-state.log" ]; then gzip "$R/full-state.log"; fi
date -u +%FT%TZ > "$R/finished.utc"
