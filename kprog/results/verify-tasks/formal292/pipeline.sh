#!/bin/bash
bash /workspaces/kprog-raw/formal292/run.sh check make check
check_exit=$?
bash /workspaces/kprog-raw/formal292/run.sh axioms lake env lean /workspaces/kprog-raw/formal292/axiom-report.lean
exit "$check_exit"
