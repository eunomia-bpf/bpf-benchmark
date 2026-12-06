import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterScalar19
open Lean Meta Elab Command Term
run_elab do
  let t ← Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterScalar19.after)) none
  let peel (t : Expr) : TermElabM (Array Expr) := do
    pure (← withTransparency .all (whnf t)).getAppArgs
  let loop ← peel t
  let index ← peel loop[0]!
  let shift ← peel index[1]!
  logInfo m!"after: {shift[1]!}"
