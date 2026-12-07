#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-xsweeprest10
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xsweeprest10/generate.py)
python3 /workspaces/kprog-raw/xsweeprest10/finish.py
