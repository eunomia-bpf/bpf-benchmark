#!/bin/bash
ulimit -v 6291456
mkdir -p /var/tmp/kprog-tmp/xframe82
taskset -c 8-19 timeout 360 python3 /workspaces/kprog-raw/xframe82/measure.py
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe82/measure.exit
