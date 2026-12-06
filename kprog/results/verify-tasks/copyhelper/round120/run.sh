#!/bin/bash
set -u
R=/workspaces/kprog-raw/copyhelper120/diagnostic
printf '%s\n' "$(date -u +%FT%TZ)" > "$R/start.utc"
taskset -c 8-11 vng --run /workspaces/.agent-state/kprog-ck/build-x86/arch/x86/boot/bzImage --cpus 4 --memory 16G --user root --rwdir "$R" --exec "insmod /workspaces/.agent-state/kprog-ck/verified-module/bpf_x86_native_lab.ko; export LD_PRELOAD=/workspaces/kprog-raw/xlsframe13/diagnostic/state_log.so STATE_LOG_FILE=/workspaces/kprog-raw/copyhelper120/diagnostic/full-state.log; python3 -I /workspaces/repository/kprog/verify/verify_guest.py /workspaces/kprog-raw/copyhelper120/diagnostic/requests.tsv /workspaces/kprog-raw/copyhelper118/gen /workspaces/kprog-raw/copyhelper120/diagnostic/verdicts 1 /workspaces/kprog-raw/copyhelper119/loads/inner"
rc=$?; echo "$rc" > "$R/exit"; date -u +%FT%TZ > "$R/end.utc"
if [ -s "$R/full-state.log" ]; then python3 "$R/analyze.py" > "$R/analyze.log" 2>&1 < /dev/null; echo $? > "$R/analyze.exit"; gzip "$R/full-state.log"; fi
