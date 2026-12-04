#!/bin/bash
export PYTHONDONTWRITEBYTECODE=1
python3 /workspaces/kprog-raw/xrangetr2/check.py current /workspaces/kprog-raw/xrangetr2/ready.tsv > /workspaces/kprog-raw/xrangetr2/early-check.log 2>&1
echo $? > /workspaces/kprog-raw/xrangetr2/early-check.rc
