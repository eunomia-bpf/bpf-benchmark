#!/bin/bash
set -eu
python3 -I /workspaces/repository/kprog/verify/verify_guest.py /workspaces/kprog-raw/xlsframe72/requests.tsv /workspaces/kprog-raw/xlsframe97/gen /workspaces/kprog-raw/xlsframe99/diagnostic/logging-only 1 /workspaces/kprog-raw/xlsframe5/inner < /dev/null
