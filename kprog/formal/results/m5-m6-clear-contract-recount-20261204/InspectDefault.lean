import KProgFormal.ClightRefinement.Arm64CiliumCallerCB
open KProgFormal.ClightRefinement
example : True := by
  run_tac do
    let mut current ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerCB.after)) none
    for _ in [:9] do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf current)
      current := node.getAppArgs[1]!
    Lean.logInfo m!"AFTER: {current}"
  trivial
