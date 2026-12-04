#!/bin/bash
while kill -0 3536709 2>/dev/null; do sleep 10; done
bash /workspaces/kprog-raw/formal79/build.sh reductions lake build KProgFormal.ClightRefinement.Arm64CntHigh KProgFormal.ClightRefinement.Arm64UaddlvHigh KProgFormal.ClightRefinement.Arm64CntVectorWrite
