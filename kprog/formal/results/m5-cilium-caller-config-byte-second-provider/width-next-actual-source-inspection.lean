import KProgFormal.ClightRefinement.Arm64CiliumCallerReaderEntry
example : True := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let actual ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless actual.isAppOfArity ctor arity do throwError "actual width prefix constructor changed"
      pure actual.getAppArgs
    let outer ← peel (← Lean.Elab.Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerVectorPointerLoopSource.after)) none) ``CC.Stmt.Ssequence 2
    let label ← peel outer[0]! ``CC.Stmt.Slabel 2
    let loop ← peel label[1]! ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let next ← peel body[1]! ``CC.Stmt.Sloop 2
    for item in next do
      match item with
      | .const name _ => Lean.logInfo m!"ACTUAL_WIDTH_LOOP_PART {name}"
      | _ => Lean.logInfo m!"ACTUAL_WIDTH_LOOP_PART {item}"
  trivial
