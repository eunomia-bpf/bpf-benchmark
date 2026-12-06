#!/bin/bash
ulimit -c 0
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/aframe181/measure-candidate.py)
printf '%s\n' "$?" > /workspaces/kprog-raw/aframe181/measurement.rc
