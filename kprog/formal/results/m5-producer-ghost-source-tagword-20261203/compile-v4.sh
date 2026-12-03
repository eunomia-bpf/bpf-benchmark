#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal37
for m in X86ProducerAbiSource X86ProducerGhostSource; do
 p=/var/tmp/kprog-tmp/formal37/lean/KProgFormal/ClightRefinement/$m.olean
 python3 "$D/run.py" "$m-v4" /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -o "$p" KProgFormal/ClightRefinement/$m.lean < /dev/null
done
