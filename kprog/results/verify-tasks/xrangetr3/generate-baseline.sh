#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xrangetr3
ulimit -v 6291456
export PYTHONDONTWRITEBYTECODE=1
 taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xrangetr3/requests.tsv /workspaces/kprog-raw/xrangetr3/baseline /var/tmp/kprog-tmp/xrangetr3/baseline 3
 echo $? > /workspaces/kprog-raw/xrangetr3/baseline-generation.rc
