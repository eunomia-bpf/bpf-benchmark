import KProgFormal.ClightRefinement.Arm64CiliumCallerContextEntry
example : True := by
  run_tac do
    let mut current ← Lean.Elab.Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerContextGPR.after)) none
    for _ in [:12] do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf current)
      unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual fixed header sequence absent"
      current := node.getAppArgs[1]!
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf current)
    unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual header continuation absent"
    for item in node.getAppArgs do
      match item with
      | .const name _ => Lean.logInfo m!"ACTUAL_HEADER_CONTINUATION {name}"
      | _ => Lean.logInfo m!"ACTUAL_HEADER_CONTINUATION {item}"
  trivial
