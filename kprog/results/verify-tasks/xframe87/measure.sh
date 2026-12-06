#!/bin/bash
(ulimit -v 6291456; timeout 1200s taskset -c 17 python3 /workspaces/kprog-raw/xframe87/measure.py)
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe87/measure.exit
