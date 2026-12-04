#!/bin/bash
set -e
R=/workspaces/kprog-raw/xrangetr2
while ! test -f "$R/generation.rc" || ! test -f "$R/early-check.rc"; do sleep 15; done
cd /var/tmp/kprog-worktrees/kprog-xrangetr2
export PYTHONDONTWRITEBYTECODE=1
python3 "$R/check.py" current > "$R/current-check.log" 2>&1
echo done > "$R/next.done"
