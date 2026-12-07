#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xframe166/diagnostic
O=/workspaces/kprog-raw/xframe166
K=/workspaces/.agent-state/kprog-ck
uname -a > "$R/guest-uname.txt"
insmod "$K/verified-module/bpf_x86_native_lab.ko"
"/workspaces/kprog-raw/xframe132/diagnostic/visits" "/workspaces/kprog-raw/xframe132/diagnostic/visits.bpf.o" "$R/preflight.tsv" /usr/bin/true
"/workspaces/kprog-raw/xframe132/diagnostic/visits" "/workspaces/kprog-raw/xframe132/diagnostic/visits.bpf.o" "$R/visits.tsv" env LD_PRELOAD=/workspaces/kprog-raw/xtetlimit118/diagnostic/state_log.so STATE_LOG_FILE="$R/full-state.log" python3 -I /workspaces/repository/kprog/verify/verify_guest.py "$O/pilot.tsv" "$O/gen" "$R/verdicts" 1 /workspaces/kprog-raw/xframe166/verdicts/inner
