import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVPendingCaller
open KProgFormal.ClightRefinement
example : True := by
  run_tac do
    let peel (term : Lean.Expr) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      pure (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)).getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVPendingCaller.rest)) none
    let source ← peel original
    let label ← peel source[0]!
    let body ← peel label[1]!
    Lean.logInfo m!"read: {body[0]!}"
    Lean.logInfo m!"write: {body[1]!}"
  trivial
