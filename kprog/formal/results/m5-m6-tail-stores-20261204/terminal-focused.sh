#!/bin/bash
while [ ! -f /workspaces/kprog-raw/formal90/tag-body.exit ]; do sleep 5; done
bash /workspaces/kprog-raw/formal90/build.sh memset-loop lake build KProgFormal.ClightRefinement.Arm64MemsetLoop
bash /workspaces/kprog-raw/formal90/build.sh resource lake build KProgFormal.ClightRefinement.Arm64ProgramEntryResourceTransport
bash /workspaces/kprog-raw/formal90/build.sh mov-provider lake build KProgFormal.ClightRefinement.Arm64CiliumCallerMOVReturnProvider
bash /workspaces/kprog-raw/formal90/build.sh provider lake build KProgFormal.ClightRefinement.Arm64CiliumCallerReturnProvider
