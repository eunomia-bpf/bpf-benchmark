#!/bin/bash
ulimit -v 6291456
taskset -c 8-19 python3 /workspaces/kprog-raw/xframe82/diagnose.py
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe82/diagnose.exit
