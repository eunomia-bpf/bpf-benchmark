#!/bin/bash
R=/workspaces/kprog-raw/formal75
while [ ! -f "$R/lake6.exit" ]; do sleep 2; done
bash "$R/build.sh" flags lake build KProgFormal.ClightRefinement.X86ShiftFlagZF KProgFormal.ClightRefinement.X86ShiftFlagSF KProgFormal.ClightRefinement.X86ShiftFlagCF KProgFormal.ClightRefinement.X86ShiftFlagOF KProgFormal.ClightRefinement.X86ShiftFlagPF
[ "$(cat "$R/flags.exit")" = 0 ] || exit 1
bash "$R/build.sh" lake7 lake build
[ "$(cat "$R/lake7.exit")" = 0 ] || exit 1
bash "$R/build.sh" check7 make check
