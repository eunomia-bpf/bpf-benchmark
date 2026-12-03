import KProgFormal.ClightRefinement.X86ProducerPushStorageSource
set_option pp.universes false
set_option pp.proofs false
set_option pp.deepTerms false
open KProgFormal.ClightRefinement
run_cmd Lean.Elab.Command.liftTermElabM do
 for n in [``X86ProducerPushStorageSource.cacheRead,``X86ProducerPushStorageSource.cacheStore,``X86ProducerPushStorageSource.lossCheck] do
  let e ← Lean.Meta.withTransparency .all (Lean.Meta.whnf (Lean.mkConst n))
  Lean.logInfo m!"{n}: {e}"
