import KProgFormal.ClightRefinement.Arm64MemcpyDestinationTag
example : True := by
  run_tac do
    let term ← Lean.Elab.Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64MemcpyDestinationTag.afterTag)) none
    let route ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
    Lean.logInfo m!"route: {route.getAppFn}"
    let a ← Lean.Meta.withTransparency .all (Lean.Meta.whnf route.getAppArgs[0]!)
    Lean.logInfo m!"setup: {a.getAppFn}"
    let b ← Lean.Meta.withTransparency .all (Lean.Meta.whnf a.getAppArgs[0]!)
    Lean.logInfo m!"select: {b.getAppFn}"
    Lean.logInfo m!"setup first: {a.getAppArgs[0]!}"
    let c ← Lean.Meta.withTransparency .all (Lean.Meta.whnf a.getAppArgs[1]!)
    Lean.logInfo m!"setup second: {c.getAppFn}"
    let d ← Lean.Meta.withTransparency .all (Lean.Meta.whnf c.getAppArgs[0]!)
    Lean.logInfo m!"setup second first: {d.getAppFn}"
    let f ← Lean.Meta.withTransparency .all (Lean.Meta.whnf c.getAppArgs[1]!)
    Lean.logInfo m!"setup second second: {f.getAppFn}"
  exact True.intro
