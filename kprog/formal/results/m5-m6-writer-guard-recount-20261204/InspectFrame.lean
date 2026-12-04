import KProgFormal.ClightRefinement.X86CallFrameStages
open KProgFormal.ClightRefinement
example : True := by
  run_tac do
    let source ← Lean.Elab.Term.elabTerm (← `(X86CallFrameStages.clear (0 : Fin 6))) none
    let mut pending := #[source]
    let mut count := 0
    for _ in [:100] do
      if pending.isEmpty then break
      let current := pending.back!
      pending := pending.pop
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf current)
      if node.isAppOfArity ``CC.Stmt.Ssequence 2 then
        pending := pending.push node.getAppArgs[1]! |>.push node.getAppArgs[0]!
      else if node.isAppOfArity ``CC.Stmt.Sloop 2 then
        pending := pending.push node.getAppArgs[0]!
      else if !node.isConstOf ``CC.Stmt.Sbreak then
        count := count + 1
        Lean.logInfo m!"COMMAND {count}: {node}"
    Lean.logInfo m!"COUNT {count}"
  trivial
