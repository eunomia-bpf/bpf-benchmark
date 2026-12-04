#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xrangetr2
ulimit -v 6291456
export PYTHONDONTWRITEBYTECODE=1
 taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xrangetr2/requests.tsv /workspaces/kprog-raw/xrangetr2/current /var/tmp/kprog-tmp/xrangetr2/current 3
 echo $? > /workspaces/kprog-raw/xrangetr2/generation.rc
