import KProgFormal.ClightRefinement.X86ProducerPushStackSource
open KProgFormal.ClightRefinement
example : True := by
  run_tac do
    let norm (e : Lean.Expr) := Lean.Meta.withTransparency .all (Lean.Meta.whnf e)
    let mut rest ← Lean.Elab.Term.elabTerm (← `(X86ProducerPushStackSource.stages)) none
    for i in [0:8] do
      let node ← norm rest
      Lean.logInfo m!"node {i}: {node.getAppFn}"
      if node.isAppOfArity ``CC.Stmt.Ssequence 2 then
        let first ← norm node.getAppArgs[0]!
        Lean.logInfo m!"first {i}: {first.getAppFn}"
        unless first.isAppOfArity ``CC.Stmt.Sloop 2 do Lean.logInfo m!"{first}"
        rest := node.getAppArgs[1]!
      else Lean.logInfo m!"{node}"
    Lean.Elab.Tactic.closeMainGoal `inspect_stages (Lean.mkConst ``True.intro)
