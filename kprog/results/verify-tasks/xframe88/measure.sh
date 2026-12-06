#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xframe88
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xframe88/measure.py)
echo $? > /workspaces/kprog-raw/xframe88/measure.exit
