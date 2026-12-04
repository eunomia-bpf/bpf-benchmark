#!/bin/bash
D=/workspaces/kprog-raw/formal78
while [ ! -f "$D/check.exit" ]; do sleep 2; done
bash "$D/build.sh" final-focused lake build KProgFormal.ClightRefinement.X86ProducerGhostStore KProgFormal.ClightRefinement.Arm64MovKeepSuffix KProgFormal.ClightRefinement.Arm64UaddlvReadReduction KProgFormal.ClightRefinement.Arm64CntReadReduction
