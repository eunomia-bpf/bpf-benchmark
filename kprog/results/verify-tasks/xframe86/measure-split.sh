#!/bin/bash
(ulimit -v 6291456; timeout 900s taskset -c 17 python3 /workspaces/kprog-raw/xframe86/measure-split.py)
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe86/split/measure.exit
