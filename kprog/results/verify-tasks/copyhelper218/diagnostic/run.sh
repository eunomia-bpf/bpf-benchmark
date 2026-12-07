#!/bin/bash
R=/workspaces/kprog-raw/copyhelper218/diagnostic
K=/workspaces/.agent-state/kprog-ck
O=/workspaces/kprog-raw/copyhelper217
 date -u +%FT%TZ > "$R/start.utc"
taskset -c 8-11 vng --run "$K/build-x86/arch/x86/boot/bzImage" --cpus 4 --memory 16G --user root --rwdir "$R" --exec "mount -t debugfs none /sys/kernel/debug; insmod $K/verified-module/bpf_x86_native_lab.ko; export LD_PRELOAD=$R/state_log.so STATE_LOG_FILE=$R/full-state.log; python3 -I /workspaces/repository/kprog/verify/verify_guest.py $O/request-0.tsv $O/gen-v2 $R/verdicts 1 $O/loads/inner"
rc=$?; echo "$rc" > "$R/exit"; date -u +%FT%TZ > "$R/end.utc"
python3 "$R/analyze.py" > "$R/analyze.log" 2>&1 < /dev/null
echo $? > "$R/analyze.exit"
gzip "$R/full-state.log"
