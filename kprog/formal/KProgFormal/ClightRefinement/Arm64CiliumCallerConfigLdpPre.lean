import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpComponent

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpPre
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpComponent

private structure Parts where
  pre : CC.Stmt
  access : CC.Stmt
  post : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual label20 pair-load tail changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigLdpOverlap.rest)) none
    let r1 ← peel original
    let r2 ← peel r1[1]!
    Lean.Elab.Tactic.closeMainGoal `actual_ldp_pre_parts (← Lean.Meta.mkAppM ``Parts.mk #[r1[0]!,r2[0]!,r2[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_ldp_pre_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def pre : CC.Stmt := by run_tac cache (← `(parts.pre))
noncomputable def access : CC.Stmt := by run_tac cache (← `(parts.access))
noncomputable def post : CC.Stmt := by run_tac cache (← `(parts.post))

theorem source : Arm64CiliumCallerConfigLdpOverlap.rest = .Ssequence pre (.Ssequence access post) := rfl

/-- The pre-access address update (stack alignment check of register 19 is
skipped because it is not SP; writeback offset 0 skips the base update) runs
to completion and keeps the pair-mode temporaries. -/
theorem pre_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ count reached, InternalRun ge count (.State procedure pre k e le memory)
      (.State procedure .Sskip k e reached memory) ∧
      reached.get ___a64_pm_load__1 = le.get ___a64_pm_load__1 ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 := by ldp_component

private theorem enterSeq (a b : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure (.Ssequence a b) k e le memory)
      (.State procedure a (.Kseq b k) e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem skipSeq (a : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure .Sskip (.Kseq a k) e le memory)
      (.State procedure a k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

/-- From the original instruction tail, the pre-access update completes and
control reaches the access dispatch. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ count reached, InternalRun ge count
      (.State procedure Arm64CiliumCallerConfigLdpOverlap.rest k e le memory)
      (.State procedure access (.Kseq post k) e reached memory) ∧
      reached.get ___a64_pm_load__1 = le.get ___a64_pm_load__1 ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 := by
  obtain ⟨n,reached,run,f1,f2,f3⟩ := pre_run e le memory (.Kseq (.Ssequence access post) k)
  refine ⟨1 + (n + (1 + 1)), reached, ?_, f1, f2, f3⟩
  rw [source]
  exact (enterSeq pre _ k e le memory).trans (run.trans ((skipSeq _ k e reached memory).trans
    (enterSeq access post k e reached memory)))

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpPre
