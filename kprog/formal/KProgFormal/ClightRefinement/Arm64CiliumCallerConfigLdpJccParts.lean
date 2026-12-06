import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpLabel2c
import KProgFormal.ClightRefinement.Arm64ConditionAll

set_option Elab.async false
set_option linter.unusedSimpArgs false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpJccParts
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  body : CC.Stmt
  selector : CC.Stmt
  choice : CC.Stmt
  call : CC.Stmt
  decision : CC.Stmt
  taken : CC.Stmt
  args : List CC.Expr
  cond : CC.Expr
  thenB : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label2c branch changed"
      pure node.getAppArgs
    let loop ← peel (← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigLdpLabel2c.landed)) none) ``CC.Stmt.Sloop 2
    let seq ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let choice ← peel seq[1]! ``CC.Stmt.Sifthenelse 3
    let forward ← peel choice[2]! ``CC.Stmt.Sloop 2
    let forwardSeq ← peel forward[0]! ``CC.Stmt.Ssequence 2
    let suffix ← peel forwardSeq[1]! ``CC.Stmt.Ssequence 2
    let elseSeq ← peel forwardSeq[0]! ``CC.Stmt.Ssequence 2
    let call ← peel elseSeq[0]! ``CC.Stmt.Scall 3
    let decision ← peel elseSeq[1]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_jcc_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[loop[0]!,seq[0]!,seq[1]!,elseSeq[0]!,elseSeq[1]!,suffix[0]!,call[2]!,choice[0]!,choice[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_jcc_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def body : CC.Stmt := by run_tac cache (← `(parts.body))
noncomputable def selector : CC.Stmt := by run_tac cache (← `(parts.selector))
noncomputable def choice : CC.Stmt := by run_tac cache (← `(parts.choice))
noncomputable def call : CC.Stmt := by run_tac cache (← `(parts.call))
noncomputable def decision : CC.Stmt := by run_tac cache (← `(parts.decision))
noncomputable def taken : CC.Stmt := by run_tac cache (← `(parts.taken))
noncomputable def args : List CC.Expr := by run_tac cache (← `(parts.args))
noncomputable def cond : CC.Expr := by run_tac cache (← `(parts.cond))
noncomputable def thenB : CC.Stmt := by run_tac cache (← `(parts.thenB))

theorem source : Arm64CiliumCallerConfigLdpLabel2c.landed = .Sloop body .Sbreak ∧
    body = .Ssequence selector choice := ⟨rfl,rfl⟩

noncomputable def conditionType : CC.Ty :=
  .Tfunction [CC.tulong,CC.tptr CC.tuchar,CC.tptr CC.tuchar,CC.tptr CC.tuchar,CC.tptr CC.tuchar] CC.tint CC.cc_default

theorem choice_source : choice = .Sifthenelse cond thenB (.Sloop (.Ssequence (.Ssequence call decision)
    (.Ssequence taken (.Slabel ___a64_sim_jcc_fallthrough_70_forward .Sskip))) .Sbreak) := rfl
theorem cond_source : cond = .Ecast (.Etempvar _t'1366 CC.tint) CC.tuchar := rfl
theorem call_source : call = .Scall (some _t'1365) (.Evar _kprog_arm64_program_condition conditionType) args := rfl
theorem decision_source : decision = .Sifthenelse (.Eunop .Onotbool (.Etempvar _t'1365 CC.tint) CC.tint)
    (.Sgoto ___a64_sim_jcc_fallthrough_70_forward) .Sskip := rfl
theorem taken_source : taken = .Sgoto _arm64_l_44 := rfl

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpJccParts
