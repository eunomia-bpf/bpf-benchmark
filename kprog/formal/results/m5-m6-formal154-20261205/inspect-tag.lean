import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterScalar20
open Lean Meta Elab Command Term
run_elab do
  let t ← Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterScalar20.after)) none
  let loop ← withTransparency .all (whnf t)
  let body ← withTransparency .all (whnf loop.getAppArgs[0]!)
  let tail ← withTransparency .all (whnf body.getAppArgs[1]!)
  logInfo m!"TAG: {tail.getAppArgs[1]!}"
