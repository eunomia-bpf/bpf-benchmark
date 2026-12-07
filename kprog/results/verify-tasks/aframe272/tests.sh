#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe272 || exit 1
ulimit -v 6291456
PYTHONDONTWRITEBYTECODE=1 python3 kprog/arm64/test_optimizer_region.py kprog/arm64/.build/optimizer-region /var/tmp/kprog-tmp/aframe272/fixtures /workspaces/kprog-raw/aframe272/tests.json --snapshot-late-only
printf '%s\n' "$?" > /workspaces/kprog-raw/aframe272/tests.rc
