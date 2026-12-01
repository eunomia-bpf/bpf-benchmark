import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpWidth30

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfFault
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  step : CC.Stmt
  faultLoop : CC.Stmt
  rest : CC.Stmt
  faultBody : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label30 body changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigLdpWidth30.tail)) none
    let loop ← peel original ``CC.Stmt.Sloop 2
    let seq ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let fl ← peel seq[0]! ``CC.Stmt.Sloop 2
    Lean.Elab.Tactic.closeMainGoal `actual_half_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[loop[0]!,seq[0]!,seq[1]!,fl[0]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_half_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def step : CC.Stmt := by run_tac cache (← `(parts.step))
noncomputable def faultLoop : CC.Stmt := by run_tac cache (← `(parts.faultLoop))
noncomputable def rest : CC.Stmt := by run_tac cache (← `(parts.rest))
noncomputable def faultBody : CC.Stmt := by run_tac cache (← `(parts.faultBody))

theorem source : Arm64CiliumCallerConfigLdpWidth30.tail = .Sloop step .Sbreak ∧
    step = .Ssequence faultLoop rest ∧ faultLoop = .Sloop faultBody .Sbreak := ⟨rfl,rfl,rfl⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfFault
