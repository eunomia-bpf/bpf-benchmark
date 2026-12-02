import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkSource
import KProgFormal.ClightRefinement.Arm64Producer

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLink
open Arm64CiliumCallerUnit


theorem label_present :
    (CC.findLabel label procedure.fn_body .Kstop).isSome = true := by decide +kernel

noncomputable def site : CC.Stmt := ((CC.findLabel label procedure.fn_body .Kstop).get label_present).1


noncomputable def writer : CC.Stmt := by
  run_tac do
    let info ← Lean.getConstInfo
      ``Arm64CiliumCallerUnit.s_trusted_arm64_arm64_sim_xdp_9291
    let mut pending := #[info.value!]
    let mut found : Option Lean.Expr := none
    while !pending.isEmpty do
      let value := pending.back!
      pending := pending.pop
      if value.isAppOfArity ``CC.Stmt.Slabel 2 &&
          value.getAppArgs[0]!.isConstOf ``Arm64CiliumCallerUnit._arm64_l_54 then
        if found.isSome then throwError "duplicate actual LINK label"
        found := some value.getAppArgs[1]!
      else
        pending := pending ++ value.getAppArgs
    let some outer := found | throwError "actual LINK label absent from source part"
    unless outer.isAppOfArity ``CC.Stmt.Sloop 2 do throwError "actual LINK loop changed"
    let body := outer.getAppArgs[0]!
    unless body.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual LR sequence changed"
    Lean.Elab.Tactic.closeMainGoal `actual_inline_writer body.getAppArgs[1]!

noncomputable def lrStatement : CC.Stmt :=
  .Sassign (.Evar ___a64_lr CC.tulong) (.Econst_long token CC.tulong)

theorem site_source : site = .Sloop (.Ssequence lrStatement writer) .Sbreak := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []


noncomputable def allocation (m : CC.Mem) : CC.Env × CC.Mem :=
  CC.doAllocVariables ge.genv_cenv CC.emptyEnv m procedure.fn_vars

end KProgFormal.ClightRefinement.Arm64CiliumCallerLink
