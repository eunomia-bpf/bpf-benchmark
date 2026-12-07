#!/bin/bash
set -e
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/vfhist9/generate.py) > /workspaces/kprog-raw/vfhist9/generate.log 2>&1 < /dev/null
python3 /workspaces/kprog-raw/vfhist9/complete-candidate.py < /dev/null
