#!/bin/bash
set -eu
cd /workspaces/repository
R=/workspaces/kprog-raw/xmisc
INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner REQ=$R/requests.tsv MEM=16G CPUS=18-19 VCPUS=2 bash kprog/verify/run_guest.sh 1 /workspaces/kprog-raw/xhelparg2/gen "$R/verdicts"
