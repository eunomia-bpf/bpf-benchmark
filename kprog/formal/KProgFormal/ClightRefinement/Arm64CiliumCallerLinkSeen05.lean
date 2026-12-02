import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkSeen04

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLink

/-- Exact identifier-trie state after the next original numeric source slice. -/
noncomputable def seen5 : CC.PTree Unit := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(ClightUniqueNames.advance
      ((variableKeys.drop 320).take 64) seen4)) none
    let result ← Lean.Meta.withTransparency .all (Lean.Meta.reduce original)
    unless result.isAppOfArity ``Option.some 2 do throwError "original source identifier slice contains a duplicate"
    Lean.Elab.Tactic.closeMainGoal `actual_identifier_trie_checkpoint result.getAppArgs[1]!

theorem seen5_source : ClightUniqueNames.advance ((variableKeys.drop 320).take 64) seen4 = some seen5 := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

end KProgFormal.ClightRefinement.Arm64CiliumCallerLink
