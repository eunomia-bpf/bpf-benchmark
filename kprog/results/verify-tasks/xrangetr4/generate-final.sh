#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xrangetr4
ulimit -v 6291456
export PYTHONDONTWRITEBYTECODE=1
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xrangetr4/requests.tsv /workspaces/kprog-raw/xrangetr4/final /var/tmp/kprog-tmp/xrangetr4/final 3
echo $? > /workspaces/kprog-raw/xrangetr4/generation.rc
