#!/bin/bash
ulimit -c 0
ulimit -v 6291456
R=/workspaces/kprog-raw/aframe217
T=/var/tmp/kprog-tmp/aframe217
python3 "$R/phase.py" extract-attempt3 "$T/optimizer-region" "$T/candidate.bc" "$T/split-candidate.bc" arm64_l_2b6c arm64_l_2da8
rc=$?
if [ "$rc" -eq 0 ]; then
python3 "$R/phase.py" optimization-attempt3 /usr/bin/opt-18 '-passes=function(simplifycfg),default<O2>' "$T/split-candidate.bc" -o "$T/optimized.bc"
rc=$?
fi
printf '%s\n' "$rc" > "$R/probe-attempt3.rc"
