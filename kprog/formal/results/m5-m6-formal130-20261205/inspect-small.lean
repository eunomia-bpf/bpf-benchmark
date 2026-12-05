import KProgFormal.ClightRefinement.Arm64MemcpyAbiRead
open KProgFormal.ClightRefinement
example : True := by
  run_tac do
    let norm (e : Lean.Expr) := Lean.Meta.withTransparency .all (Lean.Meta.whnf e)
    let root ← norm (← Lean.Elab.Term.elabTerm (← `(Arm64MemcpyAbiRead.stack)) none)
    let first ← norm root.getAppArgs[0]!
    let yes ← norm first.getAppArgs[1]!
    let no ← norm yes.getAppArgs[2]!
    Lean.logInfo m!"guard choice: {← Lean.Meta.ppExpr no}"
    let branch ← norm root.getAppArgs[1]!
    let selected ← norm branch.getAppArgs[1]!
    let setup ← norm selected.getAppArgs[0]!
    Lean.logInfo m!"source choice: {← Lean.Meta.ppExpr setup}"
    let rest ← norm selected.getAppArgs[1]!
    let sp ← norm rest.getAppArgs[0]!
    Lean.logInfo m!"sp setup: {← Lean.Meta.ppExpr sp}"
  exact True.intro
