#!/bin/bash
R=/workspaces/kprog-raw/formal75
bash "$R/build.sh" continuation lake build KProgFormal.ClightRefinement.X86ShiftLeftClassify KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfDataSelect KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextTag KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextRead KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextImmediate KProgFormal.ClightRefinement.Arm64LinkedProgram
[ "$(cat "$R/continuation.exit")" = 0 ] || exit 1
bash "$R/build.sh" lake4 lake build
[ "$(cat "$R/lake4.exit")" = 0 ] || exit 1
bash "$R/build.sh" check4 make check
