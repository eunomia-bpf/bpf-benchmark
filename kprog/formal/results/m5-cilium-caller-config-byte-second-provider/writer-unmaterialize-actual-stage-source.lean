import KProgFormal.ClightRefinement.Arm64CiliumCallerMemoryWriterWord
example : True := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let actual ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless actual.isAppOfArity ctor arity do throwError "actual unmaterialize stage constructor changed"
      pure actual.getAppArgs
    let outer ← peel (← Lean.Elab.Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerMemoryWriterWord.after)) none) ``CC.Stmt.Ssequence 2
    Lean.logInfo m!"ACTUAL_PRE_UNMATERIALIZE {outer[0]!}"
    let guarded ← peel outer[1]! ``CC.Stmt.Ssequence 2
    let first ← peel guarded[0]! ``CC.Stmt.Ssequence 2
    Lean.logInfo m!"ACTUAL_UNMATERIALIZE_GUARD {first[0]!}"
    let choice ← peel first[1]! ``CC.Stmt.Sifthenelse 3
    Lean.logInfo m!"ACTUAL_UNMATERIALIZE_CHOSEN {choice[1]!}"
  trivial
