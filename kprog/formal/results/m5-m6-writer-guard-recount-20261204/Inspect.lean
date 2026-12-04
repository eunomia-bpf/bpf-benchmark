import KProgFormal.ClightRefinement.Arm64CiliumCallerWriter
open KProgFormal.ClightRefinement
example : True := by
  run_tac do
    let value ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerWriter.rest)) none
    let mut node := value
    for _ in [:3] do
      node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf node)
      unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "sequence expected"
      let head ← Lean.Meta.withTransparency .all (Lean.Meta.whnf node.getAppArgs[0]!)
      Lean.logInfo m!"HEAD {head}"
      node := node.getAppArgs[1]!
  trivial
