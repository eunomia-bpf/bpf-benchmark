#!/bin/bash
R=/workspaces/kprog-raw/formal75
while [ ! -f "$R/lake2.exit" ]; do sleep 2; done
bash "$R/build.sh" dependents lake build KProgFormal.ClightRefinement.X86ShiftLeftCarry KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfReadHead KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextALU KProgFormal.ClightRefinement.Arm64RegisterReads
[ "$(cat "$R/dependents.exit")" = 0 ] || exit 1
bash "$R/build.sh" lake3 lake build
[ "$(cat "$R/lake3.exit")" = 0 ] || exit 1
bash "$R/build.sh" check3 make check
