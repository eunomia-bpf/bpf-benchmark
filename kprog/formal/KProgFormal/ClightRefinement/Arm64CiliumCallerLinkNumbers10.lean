import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkNumbers09

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLink

/-- Numeric identifiers for the exact original source slice starting at 640. -/
noncomputable def numberChunk10 : List Nat := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(((variableNames.drop 640).take 64).map CC.Positive.toNat)) none
    let cached ← Lean.Meta.withTransparency .all (Lean.Meta.reduce original)
    Lean.Elab.Tactic.closeMainGoal `actual_local_number_slice cached

/-- The kernel checks each source-to-number slice independently. -/
theorem number_chunk10_source : ((variableNames.drop 640).take 64).map CC.Positive.toNat = numberChunk10 := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

end KProgFormal.ClightRefinement.Arm64CiliumCallerLink
