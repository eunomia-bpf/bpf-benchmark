import KProgFormal.ClightRefinement.Arm64CiliumCallerStackTags
example : True := by
  run_tac do
    let mut current ← Lean.Elab.Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerStackTags.afterStackTags)) none
    for _ in [:2] do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf current)
      unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual SP/is_xdp sequence absent"
      current := node.getAppArgs[1]!
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf current)
    unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual scalar continuation absent"
    for item in node.getAppArgs do
      match item with
      | .const name _ => Lean.logInfo m!"ACTUAL_SCALAR_CONTINUATION {name}"
      | _ => Lean.logInfo m!"ACTUAL_SCALAR_CONTINUATION {item}"
  trivial
