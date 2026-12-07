#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xlsframe119/diagnostic
K=/workspaces/.agent-state/kprog-ck
V=/workspaces/kprog-raw/xlsframe113/diagnostic/visits
uname -a > "$R/guest-uname.txt"
insmod "$K/verified-module/bpf_x86_native_lab.ko"
"$V" /workspaces/kprog-raw/xlsframe113/diagnostic/visits.bpf.o "$R/preflight.tsv" /usr/bin/true
"$V" /workspaces/kprog-raw/xlsframe113/diagnostic/visits.bpf.o "$R/visits.tsv" env LD_PRELOAD=/workspaces/kprog-raw/xtetlimit118/diagnostic/state_log.so STATE_LOG_FILE="$R/full-state.log" python3 -I /workspaces/repository/kprog/verify/verify_guest.py /workspaces/kprog-raw/xlsframe72/requests.tsv /workspaces/kprog-raw/xlsframe119/gen "$R/verdicts" 1 /workspaces/kprog-raw/xlsframe5/inner
