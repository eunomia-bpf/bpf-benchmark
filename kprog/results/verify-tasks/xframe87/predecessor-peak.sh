#!/bin/bash
(ulimit -v 6291456; timeout 300s taskset -c 18 python3 /workspaces/kprog-raw/xframe87/predecessor-peak.py)
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe87/predecessor-peak.exit
