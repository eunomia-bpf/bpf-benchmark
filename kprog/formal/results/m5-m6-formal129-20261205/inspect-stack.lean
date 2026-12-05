import KProgFormal.ClightRefinement.Arm64MemcpyAbiRead
example : True := by
  run_tac do
    let term ← Lean.Elab.Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64MemcpyAbiRead.stack)) none
    let route ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
    Lean.logInfo m!"route: {route.getAppFn}"
    Lean.logInfo m!"first source: {route.getAppArgs[0]!.getAppFn}"
    let a ← Lean.Meta.withTransparency .all (Lean.Meta.whnf route.getAppArgs[0]!)
    Lean.logInfo m!"first: {a.getAppFn}"
  exact True.intro
