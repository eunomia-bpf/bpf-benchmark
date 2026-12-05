import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterPrefix20
open Lean Meta Elab Command Term
run_elab do
  let t ← Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterPrefix20.after)) none
  let a ← withTransparency .all (whnf t)
  let b ← withTransparency .all (whnf a.getAppArgs[2]!)
  let c ← withTransparency .all (whnf b.getAppArgs[1]!)
  let d ← withTransparency .all (whnf c.getAppArgs[1]!)
  logInfo m!"SP: {d}"
