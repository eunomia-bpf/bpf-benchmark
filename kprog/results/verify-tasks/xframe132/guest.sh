#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xframe132/diagnostic
O=/workspaces/kprog-raw/xframe131/next
K=/workspaces/.agent-state/kprog-ck
uname -a > "$R/guest-uname.txt"
insmod "$K/verified-module/bpf_x86_native_lab.ko"
"$R/visits" "$R/visits.bpf.o" "$R/preflight.tsv" /usr/bin/true
"$R/visits" "$R/visits.bpf.o" "$R/visits.tsv" env LD_PRELOAD=/workspaces/kprog-raw/xtetlimit118/diagnostic/state_log.so STATE_LOG_FILE="$R/full-state.log" python3 -I /workspaces/repository/kprog/verify/verify_guest.py "$O/pilot.tsv" "$O/gen" "$R/verdicts" 1 "$O/verdicts/inner"
