#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-xsweeprest8
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xsweeprest8/generate.py)
python3 /workspaces/kprog-raw/xsweeprest8/finish.py
