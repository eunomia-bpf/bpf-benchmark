#!/bin/bash
python3 /workspaces/kprog-raw/aframe118/analyze.py < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/aframe118/analysis.rc
exit "$rc"
