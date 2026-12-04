import KProgFormal.ClightRefinement.Arm64CiliumCallerWriterPrefix
open KProgFormal.ClightRefinement
example : True := by
  run_tac do
    let value ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerWriterPrefix.guard)) none
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf value)
    Lean.logInfo m!"HEAD {node.getAppArgs[0]!}"
  trivial
