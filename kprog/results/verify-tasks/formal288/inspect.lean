import KProgFormal.ClightRefinement.X86CallFrameEntry
open KProgFormal.ClightRefinement
run_elab do
  let norm (e : Lean.Expr) := Lean.Meta.withTransparency .all (Lean.Meta.whnf e)
  let mut rest ← Lean.Elab.Term.elabTerm (← `(X86CallFrameEntry.afterSp)) none
  for i in [0:3] do
    let node ← norm rest
    let args := node.getAppArgs
    Lean.logInfo m!"prefix {i}: {← Lean.Meta.ppExpr args[0]!}"
    rest := args[1]!
