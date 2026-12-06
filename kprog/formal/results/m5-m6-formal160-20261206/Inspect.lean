import KProgFormal.ClightRefinement.Arm64CiliumCallerADRPMOVGOTFragment
open KProgFormal.ClightRefinement
example : True := by
  run_tac do
    let peel (term : Lean.Expr) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      pure (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)).getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerGOTSource.rest)) none
    let source ← peel original
    let label ← peel source[0]!
    let loop ← peel label[1]!
    let body ← peel loop[0]!
    let width ← peel body[0]!
    Lean.logInfo m!"width call: {width[0]!}"
    Lean.logInfo m!"width set: {width[1]!}"
    let main ← peel body[1]!
    let mainBody ← peel main[0]!
    let fault ← peel mainBody[0]!
    let faultBody ← peel fault[0]!
    let faultRest ← peel faultBody[1]!
    let choice ← peel faultRest[0]!
    let tagGroup ← peel choice[1]!
    Lean.logInfo m!"fault init: {faultBody[0]!}"
    Lean.logInfo m!"choice: {choice[0]!}"
    let tagLoop ← peel tagGroup[0]!
    let tagBody ← peel tagLoop[0]!
    let tagRest ← peel tagBody[1]!
    let tagChoice ← peel tagRest[0]!
    let lower ← peel tagChoice[2]!
    Lean.logInfo m!"lower: {lower[0]!}"
    Lean.logInfo m!"lower yes: {lower[1]!}"
    let yes ← peel lower[1]!
    Lean.logInfo m!"yes first: {yes[0]!}"
    Lean.logInfo m!"yes tail: {yes[1]!}"
  trivial
