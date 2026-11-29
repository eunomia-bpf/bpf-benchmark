import KProgFormal.ClightRefinement.Arm64CiliumCallerStackBytes
open KProgFormal.ClightRefinement
example : True := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual header shape changed"
      pure node.getAppArgs
    let mut current ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerContextGPR.after)) none
    for n in [:12] do
      let outer ← peel current ``CC.Stmt.Ssequence 2
      let assign ← peel outer[0]! ``CC.Stmt.Sassign 2
      current := outer[1]!
      let rhs ← Lean.Meta.withTransparency .all (Lean.Meta.whnf assign[1]!)
      let source ← peel (if rhs.isAppOfArity ``CC.Expr.Eaddrof 2 then rhs.getAppArgs[0]! else rhs) ``CC.Expr.Evar 2
      Lean.logInfo m!"header source {n}: {source[0]!.constName!}"
    Lean.Elab.Tactic.closeMainGoal `header_sources_diagnostic (Lean.mkConst ``True.intro)
