#!/bin/bash
set -eu
cd /workspaces/repository
D=kprog/formal/results/m5-producer-push-rsp-address-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
for M in X86ProducerPushPrefix X86ProducerPushReadPrefix X86ProducerPushRspAddress; do
 O=/var/tmp/kprog-tmp/formal62/lean/KProgFormal/ClightRefinement/$M.olean
 if [ -L "$O" ]; then unlink "$O"; fi
 python3 "$D/run.py" "$M-after-prefix" "$L" -j2 -o "$O" KProgFormal/ClightRefinement/$M.lean || exit $?
done
