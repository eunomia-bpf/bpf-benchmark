#!/bin/bash
(ulimit -v 6291456; exec taskset -c 8-19 python3 /workspaces/kprog-raw/xframe68/layout.py) < /dev/null
