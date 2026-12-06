#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xtetlimit121/diagnostic
O=/workspaces/kprog-raw/xtetlimit117
K=/workspaces/.agent-state/kprog-ck
uname -a > "$R/guest-uname.txt"
grep -E ' (do_check|_stext)$' /proc/kallsyms > "$R/guest-symbols.txt"
insmod "$K/verified-module/bpf_x86_native_lab.ko"
"$R/visits" "$R/visits.bpf.o" "$R/preflight.tsv" /usr/bin/true
"$R/visits" "$R/visits.bpf.o" "$R/visits.tsv" env LD_PRELOAD=/workspaces/kprog-raw/xtetlimit118/diagnostic/state_log.so STATE_LOG_FILE="$R/full-state.log" python3 -I /workspaces/repository/kprog/verify/verify_guest.py "$O/post-13aOPX-request.tsv" "$O/gen" "$R/verdicts" 1 "$O/inner"
