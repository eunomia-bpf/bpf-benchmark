import KProgFormal.ClightRefinement.Arm64CiliumCallerOperandGuard
example : True := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let actual ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless actual.isAppOfArity ctor arity do throwError "actual SP alignment constructor changed"
      pure actual.getAppArgs
    let outer ← peel (← Lean.Elab.Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerOperandGuard.after)) none) ``CC.Stmt.Ssequence 2
    let group ← peel outer[0]! ``CC.Stmt.Sloop 2
    let groupBody ← peel group[0]! ``CC.Stmt.Ssequence 2
    let alignment ← peel groupBody[0]! ``CC.Stmt.Sloop 2
    let body ← peel alignment[0]! ``CC.Stmt.Ssequence 2
    let branch ← peel body[0]! ``CC.Stmt.Sifthenelse 3
    let stores ← peel branch[1]! ``CC.Stmt.Ssequence 2
    let source ← peel stores[0]! ``CC.Stmt.Sset 2
    match source[0]! with
    | .const name _ => Lean.logInfo m!"ACTUAL_SP_LOAD_TEMP {name}"
    | item => Lean.logInfo m!"ACTUAL_SP_LOAD_TEMP {item}"
  trivial
