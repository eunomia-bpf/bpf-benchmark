#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xmisc12
mkdir -p "$R/current13-verdicts"
exec taskset -c 18-19 vng --run /workspaces/.agent-state/kprog-ck/build-x86/arch/x86/boot/bzImage --cpus 2 --memory 16G --user root --rwdir "$R/current13-verdicts" --exec "bash $R/guest-current13.sh"
