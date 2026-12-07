#!/bin/bash
R=/workspaces/kprog-raw/xframe198/diagnostic
K=/workspaces/.agent-state/kprog-ck
O=/workspaces/kprog-raw/xframe197
printf '%s\n' "$(date -u +%FT%TZ)" > "$R/start.utc"
taskset -c 16-19 vng --run "$K/build-x86/arch/x86/boot/bzImage" --cpus 4 --memory 16G --user root --rwdir "$R" --exec "insmod $K/verified-module/bpf_x86_native_lab.ko; export LD_PRELOAD=$R/state_log.so STATE_LOG_FILE=$R/full-state.log; python3 -I /workspaces/repository/kprog/verify/verify_guest.py $O/pilot.tsv $O/gen $R/verdicts 1 /workspaces/kprog-raw/xframe197/verdicts/inner"
rc=$?; echo "$rc" > "$R/exit"; date -u +%FT%TZ > "$R/end.utc"

