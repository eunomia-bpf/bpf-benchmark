#!/bin/bash
R=/workspaces/kprog-raw/formal75
bash "$R/build.sh" observers lake build KProgFormal.ClightRefinement.Arm64Producer KProgFormal.ClightRefinement.X86LogicFlagClassify KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfDataPointer KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextSequence KProgFormal.ClightRefinement.X86ShiftFlagInputs
[ "$(cat "$R/observers.exit")" = 0 ] || exit 1
bash "$R/build.sh" lake5 lake build
[ "$(cat "$R/lake5.exit")" = 0 ] || exit 1
bash "$R/build.sh" check5 make check
