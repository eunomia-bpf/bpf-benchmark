import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpWidth

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSetup
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  inner : CC.Stmt
  rest : CC.Stmt
  idxLoopBody : CC.Stmt
  pmIndexSet : CC.Stmt
  accessPair : CC.Stmt
  accessSet : CC.Stmt
  loadSet : CC.Stmt
  slotsSet : CC.Stmt
  hiSet : CC.Stmt
  next : CC.Stmt
  last : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label20 LDP setup changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigLdpWidth.tail)) none
    let loop ← peel original ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let innerLoop ← peel body[0]! ``CC.Stmt.Sloop 2
    let idxBody ← peel innerLoop[0]! ``CC.Stmt.Ssequence 2
    let r1 ← peel body[1]! ``CC.Stmt.Ssequence 2
    let access ← peel r1[0]! ``CC.Stmt.Ssequence 2
    let r2 ← peel r1[1]! ``CC.Stmt.Ssequence 2
    let r3 ← peel r2[1]! ``CC.Stmt.Ssequence 2
    let r4 ← peel r3[1]! ``CC.Stmt.Ssequence 2
    let r5 ← peel r4[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_ldp_setup_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[body[0]!,body[1]!,innerLoop[0]!,idxBody[1]!,access[0]!,access[1]!,r2[0]!,r3[0]!,r4[0]!,r5[0]!,r5[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_ldp_setup_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def inner : CC.Stmt := by run_tac cache (← `(parts.inner))
noncomputable def rest : CC.Stmt := by run_tac cache (← `(parts.rest))
noncomputable def next : CC.Stmt := by run_tac cache (← `(parts.next))
noncomputable def last : CC.Stmt := by run_tac cache (← `(parts.last))

theorem source : Arm64CiliumCallerConfigLdpWidth.tail = .Sloop (.Ssequence inner rest) .Sbreak := rfl

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  (((((((le.set ___kprog_a64_pair_idx__1 (.Vint (0#32))).set ___a64_pm_index__1 (.Vint (0#32))).set _t'885 (.Vint (0#32))).set
    ___a64_pm_access__1 (.Vint (0#32))).set ___a64_pm_load__1 (.Vint (1#32))).set ___a64_pm_slots__1 (.Vint (2#32))).set
    ___a64_pm_hi__1 (.Vint (8#32)))

private theorem distinct :
    (___a64_l_width__6 = ___kprog_a64_pair_idx__1) = False ∧ (___kprog_a64_pair_idx__1 = ___a64_l_width__6) = False ∧
    (___a64_l_width__6 = ___a64_pm_index__1) = False ∧ (___a64_pm_index__1 = ___a64_l_width__6) = False ∧
    (___a64_l_width__6 = _t'885) = False ∧ (_t'885 = ___a64_l_width__6) = False ∧
    (___a64_l_width__6 = ___a64_pm_access__1) = False ∧ (___a64_pm_access__1 = ___a64_l_width__6) = False ∧
    (___a64_l_width__6 = ___a64_pm_load__1) = False ∧ (___a64_pm_load__1 = ___a64_l_width__6) = False ∧
    (___a64_l_width__6 = ___a64_pm_slots__1) = False ∧ (___a64_pm_slots__1 = ___a64_l_width__6) = False ∧
    (___kprog_a64_pair_idx__1 = ___a64_pm_index__1) = False ∧ (___a64_pm_index__1 = ___kprog_a64_pair_idx__1) = False ∧
    (___a64_pm_index__1 = _t'885) = False ∧ (_t'885 = ___a64_pm_index__1) = False ∧
    (___a64_pm_access__1 = _t'885) = False ∧ (_t'885 = ___a64_pm_access__1) = False ∧
    (___a64_pm_access__1 = ___a64_pm_index__1) = False ∧ (___a64_pm_index__1 = ___a64_pm_access__1) = False := by
  refine ⟨?_,?_,?_,?_,?_,?_,?_,?_,?_,?_,?_,?_,?_,?_,?_,?_,?_,?_,?_,?_⟩ <;> exact eq_false (by decide +kernel)

theorem run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (width : le.get ___a64_l_width__6 = some (.Vint (8#32))) :
    InternalRun ge 28
      (.State procedure Arm64CiliumCallerConfigLdpWidth.tail (.Kloop1 Arm64CiliumCallerConfigLdpWidth.body .Sbreak k) e le memory)
      (.State procedure next (.Kseq last (.Kloop1 (.Ssequence inner rest) .Sbreak
        (.Kloop1 Arm64CiliumCallerConfigLdpWidth.body .Sbreak k))) e (resultEnv le) memory) := by
  obtain ⟨d1,d2,d3,d4,d5,d6,d7,d8,d9,d10,d11,d12,d13,d14,d15,d16,d17,d18,d19,d20⟩ := distinct
  rw [source]
  run_tac do
    for _ in [:28] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic| simp only [CC.doStep,CC.doEvalExpr,$(Lean.mkIdent `width):term,CC.typeof,
        CC.PTree.gss,CC.PTree.gso,$(Lean.mkIdent `d1):term,$(Lean.mkIdent `d2):term,$(Lean.mkIdent `d3):term,$(Lean.mkIdent `d4):term,$(Lean.mkIdent `d5):term,
        $(Lean.mkIdent `d6):term,$(Lean.mkIdent `d7):term,$(Lean.mkIdent `d8):term,$(Lean.mkIdent `d9):term,$(Lean.mkIdent `d10):term,$(Lean.mkIdent `d11):term,
        $(Lean.mkIdent `d12):term,$(Lean.mkIdent `d13):term,$(Lean.mkIdent `d14):term,$(Lean.mkIdent `d15):term,$(Lean.mkIdent `d16):term,$(Lean.mkIdent `d17):term,
        $(Lean.mkIdent `d18):term,$(Lean.mkIdent `d19):term,$(Lean.mkIdent `d20):term,ne_eq,not_false_eq_true] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSetup
