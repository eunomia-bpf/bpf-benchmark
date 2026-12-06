#!/bin/bash
ulimit -v 6291456
timeout 780 python3 /workspaces/kprog-raw/xframe81/measure.py
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe81/measure.exit
