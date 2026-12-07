#!/bin/bash
set -u
bash /workspaces/kprog-raw/aframe324/build-unit.sh < /dev/null > /workspaces/kprog-raw/aframe324/unit.log 2>&1
rc=$?
if [ "$rc" = 0 ]; then
 bash /workspaces/kprog-raw/aframe324/generate.sh < /dev/null > /workspaces/kprog-raw/aframe324/generation.log 2>&1
 rc=$?
fi
printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe324/driver-generation.rc
if [ "$rc" = 0 ]; then exec python3 /workspaces/kprog-raw/aframe324/followthrough.py < /dev/null; fi
