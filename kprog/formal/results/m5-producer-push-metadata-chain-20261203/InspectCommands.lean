import KProgFormal.ClightRefinement.X86ProducerPushMetadataSource
open KProgFormal.ClightRefinement
run_cmd Lean.Elab.Command.liftTermElabM do
  let norm (e : Lean.Expr) := Lean.Meta.withTransparency .all (Lean.Meta.whnf e)
  let rec visit (e : Lean.Expr) : Lean.MetaM Unit := do
    let n ← norm e
    if n.isAppOfArity ``CC.Stmt.Ssequence 2 then
      visit n.getAppArgs[0]!
      visit n.getAppArgs[1]!
    else if n.isAppOfArity ``CC.Stmt.Sloop 2 then
      visit n.getAppArgs[0]!
    else if !n.isConstOf ``CC.Stmt.Sbreak then
      Lean.logInfo (← Lean.Meta.ppExpr n)
  visit (← Lean.Elab.Term.elabTerm (← `(X86ProducerPushMetadataSource.clear 5)) none)
