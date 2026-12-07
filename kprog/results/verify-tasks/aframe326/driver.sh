#!/bin/bash
set -u
cd /var/tmp/kprog-worktrees/kprog-aframe326 || exit 1
bash /workspaces/kprog-raw/aframe326/generate.sh < /dev/null > /workspaces/kprog-raw/aframe326/generation.log 2>&1
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe326/driver-generation.rc
if [ "$rc" = 0 ]; then exec python3 /workspaces/kprog-raw/aframe326/followthrough.py < /dev/null; fi
