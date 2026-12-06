#!/bin/bash
(ulimit -v 6291456; taskset -c 8-11 python3 /workspaces/kprog-raw/xlsframe63/generate.py)
rc=$?
printf "%s\n" "$rc" > /workspaces/kprog-raw/xlsframe63/run.exit
