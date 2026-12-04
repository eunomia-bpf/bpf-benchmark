#!/bin/bash
set -e
R=/workspaces/kprog-raw/xcensus16
python3 "$R/refresh-index.py" < /dev/null
python3 "$R/report.py" < /dev/null
bash "$R/commit-receipt.sh"
