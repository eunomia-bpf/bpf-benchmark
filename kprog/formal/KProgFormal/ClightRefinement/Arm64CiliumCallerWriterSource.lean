import KProgFormal.ClightRefinement.Arm64CiliumCallerLink

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerWriter
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure ge allocation)

/-- Alias the actual inline writer exposed by the checked complete-site equation. -/
noncomputable def writer : CC.Stmt := Arm64CiliumCallerLink.writer

noncomputable def rest : CC.Stmt := by
  run_tac do
    let value ← Lean.Elab.Term.elabTerm (← `(writer)) none
    let outer ← Lean.Meta.withTransparency .all (Lean.Meta.whnf value)
    unless outer.isAppOfArity ``CC.Stmt.Sloop 2 do throwError "original writer loop changed"
    let body := outer.getAppArgs[0]!
    unless body.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "original SP sequence changed"
    Lean.Elab.Tactic.closeMainGoal `original_after_sp body.getAppArgs[1]!

noncomputable def oldSP : CC.Stmt :=
  .Sset ___a64_write_old_sp (.Evar ___a64_sp CC.tlong)

theorem writer_source : writer = .Sloop (.Ssequence oldSP rest) .Sbreak := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

noncomputable def continuation (k : CC.Cont) : CC.Cont :=
  .Kloop1 (.Ssequence oldSP rest) .Sbreak k

end KProgFormal.ClightRefinement.Arm64CiliumCallerWriter
