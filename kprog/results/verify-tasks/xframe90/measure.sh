#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xframe90
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xframe90/measure.py)
echo $? > /workspaces/kprog-raw/xframe90/measure.exit
