#!/bin/bash
R=/workspaces/kprog-raw/xlsframe105/diagnostic
K=/workspaces/.agent-state/kprog-ck
O=/workspaces/kprog-raw/xlsframe104/gen
S=/var/tmp/kprog-worktrees/kprog-xlsframe105
cc -shared -fPIC -O2 -o "$R/state_log.so" "$R/state_log.c" -ldl || exit 1
date -u +%FT%TZ > "$R/start.utc"
taskset -c 8-11 vng --run "$K/build-x86/arch/x86/boot/bzImage" --cpus 4 --memory 16G --user root --rwdir "$R" --exec "insmod $K/verified-module/bpf_x86_native_lab.ko; export LD_PRELOAD=$R/state_log.so STATE_LOG_FILE=$R/full-state.log; python3 -I /workspaces/repository/kprog/verify/verify_guest.py /workspaces/kprog-raw/xlsframe72/requests.tsv $O $R/verdicts 1 /workspaces/kprog-raw/xlsframe5/inner"
echo $? > "$R/exit"
date -u +%FT%TZ > "$R/end.utc"
python3 "$R/analyze.py" > "$R/analyze.log" 2>&1 < /dev/null
echo $? > "$R/analyze.exit"
if [ -f "$R/full-state.log" ]; then gzip "$R/full-state.log"; fi
