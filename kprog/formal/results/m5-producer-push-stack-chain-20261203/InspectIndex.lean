import KProgFormal.ClightRefinement.X86ProducerPushStackSource
open KProgFormal.ClightRefinement
example : True := by
  run_tac do
    let e ← Lean.Elab.Term.elabTerm (← `(X86ProducerPushStackSource.indexExpression)) none
    let v ← Lean.Meta.withTransparency .all (Lean.Meta.whnf e)
    Lean.logInfo m!"{v}"
    Lean.Elab.Tactic.closeMainGoal `inspect_index (Lean.mkConst ``True.intro)
