import KProgFormal.ClightRefinement.X86ProducerPushRspSource
open KProgFormal.ClightRefinement
example : True := by
  run_tac do
    for name in [`KProgFormal.ClightRefinement.X86ProducerPushRspSource.headerRead, `KProgFormal.ClightRefinement.X86ProducerPushRspSource.currentRead, `KProgFormal.ClightRefinement.X86ProducerPushRspSource.target] do
      let term ← Lean.Meta.withTransparency .all (Lean.Meta.whnf (← Lean.Meta.mkConstWithFreshMVarLevels name))
      Lean.logInfo m!"{name}: {term}"
  trivial
