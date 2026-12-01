import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSetup

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpOverlap
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  overlapLow : CC.Stmt
  overlapHigh : CC.Stmt
  fault : CC.Stmt
  rest : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label20 LDP overlap changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigLdpSetup.last)) none
    let r1 ← peel original ``CC.Stmt.Ssequence 2
    let r2 ← peel r1[1]! ``CC.Stmt.Ssequence 2
    let r3 ← peel r2[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_ldp_overlap_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[r1[0]!,r2[0]!,r3[0]!,r3[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_ldp_overlap_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def overlapLow : CC.Stmt := by run_tac cache (← `(parts.overlapLow))
noncomputable def overlapHigh : CC.Stmt := by run_tac cache (← `(parts.overlapHigh))
noncomputable def fault : CC.Stmt := by run_tac cache (← `(parts.fault))
noncomputable def rest : CC.Stmt := by run_tac cache (← `(parts.rest))

theorem source : Arm64CiliumCallerConfigLdpSetup.last =
    .Ssequence overlapLow (.Ssequence overlapHigh (.Ssequence fault rest)) := rfl

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  ((((le.set _t'886 (.Vint (0#32))).set _t'887 (.Vint (0#32))).set _t'888 (.Vint (0#32))).set _t'890
    (.Vint (0#32))).set _t'891 (.Vint (0#32))

private theorem distinct :
    (___a64_pm_load__1 = _t'886) = False ∧ (_t'886 = ___a64_pm_load__1) = False ∧
    (___a64_pm_load__1 = _t'887) = False ∧ (_t'887 = ___a64_pm_load__1) = False ∧
    (___a64_pm_load__1 = _t'889) = False ∧ (_t'889 = ___a64_pm_load__1) = False ∧
    (___a64_pm_load__1 = _t'888) = False ∧ (_t'888 = ___a64_pm_load__1) = False ∧
    (___a64_pm_load__1 = _t'890) = False ∧ (_t'890 = ___a64_pm_load__1) = False ∧
    (___a64_pm_load__1 = _t'892) = False ∧ (_t'892 = ___a64_pm_load__1) = False ∧
    (___a64_pm_load__1 = _t'891) = False ∧ (_t'891 = ___a64_pm_load__1) = False := by
  refine ⟨?_,?_,?_,?_,?_,?_,?_,?_,?_,?_,?_,?_,?_,?_⟩ <;> exact eq_false (by decide +kernel)

/-- From the original DST == SRC check, both writeback-overlap checks (their
pointer-tag conditions are false for the constant ABI tag mask) reach the
original read-fault statement of the pair load, with the five temporaries set. -/
theorem run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (load : le.get ___a64_pm_load__1 = some (.Vint (1#32))) :
    ∃ n, InternalRun ge n
      (.State procedure Arm64CiliumCallerConfigLdpSetup.next (.Kseq Arm64CiliumCallerConfigLdpSetup.last (.Kloop1
        (.Ssequence Arm64CiliumCallerConfigLdpSetup.inner Arm64CiliumCallerConfigLdpSetup.rest) .Sbreak
        (.Kloop1 Arm64CiliumCallerConfigLdpWidth.body .Sbreak k))) e le memory)
      (.State procedure fault (.Kseq rest (.Kloop1
        (.Ssequence Arm64CiliumCallerConfigLdpSetup.inner Arm64CiliumCallerConfigLdpSetup.rest) .Sbreak
        (.Kloop1 Arm64CiliumCallerConfigLdpWidth.body .Sbreak k))) e (resultEnv le) memory) := by
  obtain ⟨d1,d2,d3,d4,d5,d6,d7,d8,d9,d10,d11,d12,d13,d14⟩ := distinct
  apply Exists.intro
  rw [source]
  run_tac do
    let mut done := false
    for _ in [:120] do
      if !done then
        try
          Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))
          done := true
        catch _ =>
          Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
          Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
          Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
          Lean.Elab.Tactic.evalTactic (← `(tactic| simp only [CC.doStep,CC.doEvalExpr,$(Lean.mkIdent `load):term,CC.typeof,
            CC.PTree.gss,CC.PTree.gso,$(Lean.mkIdent `d1):term,$(Lean.mkIdent `d2):term,$(Lean.mkIdent `d3):term,$(Lean.mkIdent `d4):term,$(Lean.mkIdent `d5):term,
            $(Lean.mkIdent `d6):term,$(Lean.mkIdent `d7):term,$(Lean.mkIdent `d8):term,$(Lean.mkIdent `d9):term,$(Lean.mkIdent `d10):term,$(Lean.mkIdent `d11):term,
            $(Lean.mkIdent `d12):term,$(Lean.mkIdent `d13):term,$(Lean.mkIdent `d14):term,ne_eq,not_false_eq_true] <;> rfl))
    unless done do throwError "overlap run did not reach the fault statement"

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpOverlap
