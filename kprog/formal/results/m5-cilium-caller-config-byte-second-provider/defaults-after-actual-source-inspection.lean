import KProgFormal.ClightRefinement.Arm64CiliumCallerCB
example : True := by
  run_tac do
    let mut current ← Lean.Elab.Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerCB.after)) none
    for _ in [:9] do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf current)
      unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual default sequence changed"
      current := node.getAppArgs[1]!
    match current with
    | .const name _ => Lean.logInfo m!"ACTUAL_AFTER_CONSTANT {name}"
    | _ => Lean.logInfo "ACTUAL_AFTER is an inline original statement"
    for (name,info) in (← Lean.getEnv).constants.toList do
      if name.toString.startsWith "Arm64CiliumCallerUnit.s_trusted_arm64_arm64_sim_xdp_" then
        match info with
        | .defnInfo value =>
          if value.value == current then Lean.logInfo m!"EXACT_ORIGINAL_AFTER {name}"
        | _ => pure ()
  trivial
