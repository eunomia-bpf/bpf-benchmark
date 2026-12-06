#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xframe89
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xframe89/measure.py)
echo $? > /workspaces/kprog-raw/xframe89/measure.exit
