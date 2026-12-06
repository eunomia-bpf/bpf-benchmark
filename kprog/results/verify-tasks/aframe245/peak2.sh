#!/bin/bash
set -eu
bash /workspaces/kprog-raw/aframe245/build-peak2.sh
exec taskset -c 8-19 python3 /workspaces/kprog-raw/aframe245/measure-peak2.py
