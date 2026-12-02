import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkSite
import Lean

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLink

/-- Names are projected from the actual complete function without exposing
unrelated local types, temporaries or the caller body during name decisions. -/
noncomputable def variableNames : List CC.Ident := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerUnit.f_trusted_arm64_arm64_sim_xdp
    let original := info.value!
    unless original.isAppOfArity ``CC.Function.mk 6 do throwError "actual caller function changed"
    let mut rows := original.getAppArgs[3]!
    let mut names : Array Lean.Expr := #[]
    let mut done := false
    while !done do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf rows)
      if node.isAppOfArity ``List.cons 3 then
        let pair ← Lean.Meta.withTransparency .all (Lean.Meta.whnf node.getAppArgs[1]!)
        unless pair.isAppOfArity ``Prod.mk 4 do throwError "actual caller local row changed"
        names := names.push pair.getAppArgs[2]!
        rows := node.getAppArgs[2]!
      else if node.isAppOfArity ``List.nil 1 then done := true
      else throwError "actual caller locals tail changed"
    let cached ← Lean.Meta.mkListLit (Lean.mkConst ``CC.Ident) names.toList
    Lean.Elab.Tactic.closeMainGoal `actual_local_names cached

theorem variable_names_source : CC.varNames procedure.fn_vars = variableNames := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

theorem nodup_of_numbers (xs : List CC.Ident)
    (h : (xs.map CC.Positive.toNat).Nodup) : xs.Nodup :=
  List.Pairwise.of_map CC.Positive.toNat
    (fun _ _ different same => different (congrArg CC.Positive.toNat same)) h


end KProgFormal.ClightRefinement.Arm64CiliumCallerLink
