#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal || exit 2
git rev-parse HEAD > /workspaces/kprog-raw/formal146/continuations147-source.txt
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64CiliumCallerABIBase KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHelperSetup KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContextGPR KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHelperEntry KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackHelperEntry KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedABIBase KProgFormal.ClightRefinement.Arm64CiliumCallerMOVABIBase > /workspaces/kprog-raw/formal146/continuations147b.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal146/continuations147b.rc
