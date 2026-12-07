#!/bin/bash
set -eu
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xsweeprest7/generate.py)
python3 /workspaces/kprog-raw/xsweeprest7/finish.py
