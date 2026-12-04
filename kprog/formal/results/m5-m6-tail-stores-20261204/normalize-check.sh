#!/bin/bash
while [ ! -f /workspaces/kprog-raw/formal90/make-second.exit ]; do sleep 5; done
bash /workspaces/kprog-raw/formal90/build.sh tag-normalize lake build KProgFormal.ClightRefinement.X86ProducerPushExitSource
bash /workspaces/kprog-raw/formal90/build.sh mov-r30 lake build KProgFormal.ClightRefinement.Arm64CiliumCallerMOVR30Word
bash /workspaces/kprog-raw/formal90/build.sh r30 lake build KProgFormal.ClightRefinement.Arm64CiliumCallerR30Word
bash /workspaces/kprog-raw/formal90/build.sh memset lake build KProgFormal.ClightRefinement.Arm64MemsetSource
