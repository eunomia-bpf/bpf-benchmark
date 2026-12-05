#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xlsframe1
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xlsframe2/generate-capture.py)
echo $? > /workspaces/kprog-raw/xlsframe2/generate.exit
