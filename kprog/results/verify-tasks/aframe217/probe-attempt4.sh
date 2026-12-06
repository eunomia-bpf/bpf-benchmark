#!/bin/bash
ulimit -c 0
ulimit -v 6291456
R=/workspaces/kprog-raw/aframe217
T=/var/tmp/kprog-tmp/aframe217
python3 "$R/phase.py" extract-attempt4 "$T/optimizer-region" "$T/split-candidate.bc" "$T/split-two.bc" arm64_l_9e4 arm64_l_2b60
rc=$?
if [ "$rc" -eq 0 ]; then
python3 "$R/phase.py" optimization-attempt4 /usr/bin/opt-18 '-passes=function(simplifycfg),default<O2>' "$T/split-two.bc" -o "$T/optimized-two.bc"
rc=$?
fi
printf '%s\n' "$rc" > "$R/probe-attempt4.rc"
