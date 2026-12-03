#!/bin/bash
set -eu
cd /workspaces/repository
D=kprog/formal/results/m5-producer-push-metadata-current-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
LABEL=$1; shift
for M in "$@"; do
 O=/var/tmp/kprog-tmp/formal67/lean/KProgFormal/ClightRefinement/$M.olean
 if [ -L "$O" ]; then unlink "$O"; fi
 python3 "$D/run.py" "$M-$LABEL" "$L" -j2 -o "$O" KProgFormal/ClightRefinement/$M.lean < /dev/null || exit $?
done
