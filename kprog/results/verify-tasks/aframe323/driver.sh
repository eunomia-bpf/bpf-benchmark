#!/bin/bash
set -u
bash /workspaces/kprog-raw/aframe323/build-unit.sh < /dev/null > /workspaces/kprog-raw/aframe323/unit.log 2>&1
rc=$?
if [ "$rc" != 0 ]; then printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe323/generation.rc; else bash /workspaces/kprog-raw/aframe323/generate.sh < /dev/null > /workspaces/kprog-raw/aframe323/generation.log 2>&1; fi
exec python3 /workspaces/kprog-raw/aframe323/finish.py < /dev/null
