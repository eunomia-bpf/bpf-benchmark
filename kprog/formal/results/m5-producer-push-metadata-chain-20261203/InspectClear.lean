import KProgFormal.ClightRefinement.X86ProducerPushMetadataSource
open KProgFormal.ClightRefinement
set_option pp.universes false
set_option pp.proofs false
set_option pp.deepTerms false
set_option pp.maxDepth 200
set_option pp.maxSteps 100000
run_cmd Lean.Elab.Command.liftTermElabM do
  let e ← Lean.Elab.Term.elabTerm (← `(X86ProducerPushMetadataSource.clear 5)) none
  let n ← Lean.Meta.withTransparency .all (Lean.Meta.reduce e)
  Lean.logInfo (← Lean.Meta.ppExpr n)
