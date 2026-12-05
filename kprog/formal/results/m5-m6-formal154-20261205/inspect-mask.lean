import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterAddress20
open Lean Meta Elab Command Term
run_elab do
  let t ← Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterAddress20.after)) none
  let a ← withTransparency .all (whnf t)
  let mask ← withTransparency .all (whnf a.getAppArgs[0]!)
  logInfo m!"MASK: {mask}"
  let rest ← withTransparency .all (whnf a.getAppArgs[1]!)
  let action ← withTransparency .all (whnf rest.getAppArgs[0]!)
  logInfo m!"ACTION: {action}"
