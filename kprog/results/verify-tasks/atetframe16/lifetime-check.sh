#!/bin/bash
ulimit -v 6291456
timeout 1200 taskset -c 8-19 python3 /workspaces/kprog-raw/atetframe16/lifetime-check.py < /dev/null
echo $? > /workspaces/kprog-raw/atetframe16/lifetime-check.rc
