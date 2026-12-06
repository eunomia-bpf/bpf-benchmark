import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterPrefix19
open Lean Meta Elab Command Term
run_elab do
  let t ← Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterPrefix19.after)) none
  let peel (t : Expr) : TermElabM (Array Expr) := do
    pure (← withTransparency .all (whnf t)).getAppArgs
  let outer ← peel t
  let choose ← peel outer[1]!
  let tail ← peel choose[2]!
  let arm ← peel tail[1]!
  let sp ← withTransparency .all (whnf arm[1]!)
  logInfo m!"{sp}"
  logInfo m!"tail: {tail[0]!}"
