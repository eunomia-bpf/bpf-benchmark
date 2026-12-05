#!/bin/bash
R=/workspaces/kprog-raw/sregen1
W=/var/tmp/kprog-worktrees/kprog-sregen1
cd "$W" || exit 1
(ulimit -v 6291456; taskset -c 8-19 python3 kprog/verify/gen.py "$R/x86-requests.tsv" "$R/gen-x86" /var/tmp/kprog-tmp/sregen1/x86 2 > "$R/x86-generation.log" 2>&1; echo $? > "$R/x86-generation.exit") < /dev/null &
XPID=$!
echo "$XPID" > "$R/x86-generation.pid"
(ulimit -v 6291456; ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py "$R/arm64-requests.tsv" "$R/gen-arm64" /var/tmp/kprog-tmp/sregen1/arm64 1 > "$R/arm64-generation.log" 2>&1; echo $? > "$R/arm64-generation.exit") < /dev/null &
APID=$!
echo "$APID" > "$R/arm64-generation.pid"
wait "$XPID"; wait "$APID"
date -u +%FT%TZ > "$R/generation.finished"
