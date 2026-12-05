#!/bin/bash
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/atetframe29/measure.py < /dev/null)
echo $? > /workspaces/kprog-raw/atetframe29/measure.rc
