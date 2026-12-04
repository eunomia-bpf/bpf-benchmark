#!/bin/bash
bash /workspaces/kprog-raw/formal90/build.sh tail-effects lake build KProgFormal.ClightRefinement.X86ProducerPushExitSource
bash /workspaces/kprog-raw/formal90/build.sh mov-r30-tag lake build KProgFormal.ClightRefinement.Arm64CiliumCallerMOVR30Tag
bash /workspaces/kprog-raw/formal90/build.sh r30-tag lake build KProgFormal.ClightRefinement.Arm64CiliumCallerR30Tag
