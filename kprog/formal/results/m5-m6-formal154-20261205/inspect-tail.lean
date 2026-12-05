import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterAddress20
open Lean Meta Elab Command Term
run_elab do
  let t ← Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterAddress20.rest)) none
  let a ← withTransparency .all (whnf t)
  let read ← withTransparency .all (whnf a.getAppArgs[0]!)
  logInfo m!"READ {read}"
  let guard ← withTransparency .all (whnf a.getAppArgs[1]!)
  logInfo m!"GUARD {guard.getAppArgs[0]!}"
