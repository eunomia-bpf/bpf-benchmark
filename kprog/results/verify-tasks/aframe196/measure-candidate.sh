#!/bin/bash
ulimit -c 0
cd /var/tmp/kprog-worktrees/kprog-aframe196 || exit 1
python3 /workspaces/kprog-raw/aframe196/compact/prepare-source.py > /workspaces/kprog-raw/aframe196/compact/prepare-source.log 2>&1 < /dev/null || exit 1
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/aframe196/compact/measure-candidate.py)
printf '%s\n' "$?" > /workspaces/kprog-raw/aframe196/compact/measurement.rc

cd /workspaces/repository || exit 1
if [ -f /workspaces/kprog-raw/aframe196/compact/generation.rc ]; then
  bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop aframe196 > /workspaces/kprog-raw/aframe196/worktree-drop.log 2>&1 < /dev/null
fi
