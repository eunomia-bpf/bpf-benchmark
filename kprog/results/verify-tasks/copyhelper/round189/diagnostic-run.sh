#!/bin/bash
D=/workspaces/kprog-raw/copyhelper189/diagnostic
K=/workspaces/.agent-state/kprog-ck
W=/var/tmp/kprog-worktrees/kprog-copyhelper188
O=/workspaces/kprog-raw/copyhelper188
 date -u +%FT%TZ > "$D/start.utc"
taskset -c 8-11 vng --run "$K/build-x86/arch/x86/boot/bzImage" --cpus 3 --memory 16G --user root --rwdir "$D" --exec "insmod $K/verified-module/bpf_x86_native_lab.ko; export LD_PRELOAD=$D/state_log.so STATE_LOG_FILE=$D/full-state.log; python3 -I /workspaces/repository/kprog/verify/verify_guest.py /workspaces/kprog-raw/copyhelper189/requests.tsv $O/gen $D/verdicts 1 $O/loads/inner"
echo $? > "$D/exit"
date -u +%FT%TZ > "$D/end.utc"
python3 "$D/analyze.py" > "$D/analyze.log" 2>&1 < /dev/null
echo $? > "$D/analyze.exit"
if [ -f "$D/full-state.log" ]; then gzip "$D/full-state.log"; fi
