#!/bin/bash
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal21
python3 "$D/run.py" assign-final /root/.elan/toolchains/leanprover--lean4---v4.35.0/bin/lean -j1 -o /workspaces/repository/kprog/formal/.lake/build/lib/lean/KProgFormal/ClightRefinement/X86CallFrameClearWord.olean /workspaces/repository/kprog/formal/KProgFormal/ClightRefinement/X86CallFrameClearWord.lean || exit $?
python3 "$D/run.py" assign-queries /root/.elan/toolchains/leanprover--lean4---v4.35.0/bin/lean -j1 "$D/PublicQueries.lean"
printf '%s\n' "$?" > "$D/check-final.exit"
