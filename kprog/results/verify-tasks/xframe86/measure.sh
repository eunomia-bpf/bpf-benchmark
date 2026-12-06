#!/bin/bash
(ulimit -v 6291456; timeout 900s taskset -c 18 python3 /workspaces/kprog-raw/xframe86/measure.py)
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe86/measure.exit
