import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextALU
import KProgFormal.ClightRefinement.Arm64RegisterReads

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextRead
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)

private structure Parts where
  call : CC.Stmt
  save : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigNextALU.lhs)) none
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual label34 lhs sequence changed"
    Lean.Elab.Tactic.closeMainGoal `actual_next_lhs_parts
      (← Lean.Meta.mkAppM ``Parts.mk node.getAppArgs)
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_next_lhs_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def call : CC.Stmt := by run_tac cache (← `(parts.call))
noncomputable def save : CC.Stmt := by run_tac cache (← `(parts.save))
private noncomputable def readerType : CC.Ty := .Tfunction
  [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong] CC.tulong CC.cc_default
private noncomputable def entryExpr : CC.Expr := .Eaddrof
  (.Evar ___a64_entry (.Tstruct _kprog_arm64_entry CC.noattr)) (CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr))

theorem source : Arm64CiliumCallerConfigNextALU.lhs = .Ssequence call save ∧
    call = .Scall (some _t'1446) (.Evar _kprog_arm64_program_read readerType)
      [entryExpr,.Econst_int (9#32) CC.tuint] ∧
    save = .Sset ___a64_alu_lhs__1 (.Etempvar _t'1446 CC.tulong) := ⟨rfl,rfl,rfl⟩

noncomputable def resultEnv (le : CC.TempEnv) (value : CC.Val) : CC.TempEnv :=
  (le.set _t'1446 value).set ___a64_alu_lhs__1 value
noncomputable def continuation (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'1446) procedure e le (.Kseq save k)

/-- The original label34 read executes the actual complete support-unit reader.
It retains either the observed scalar or the represented block pointer. -/
theorem execute (world : CC.CGenv) (layout : Arm64RegisterReads.GprLayout world)
    (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (entry callee frontier : CC.Block) (value : CC.Val) (raw : BitVec 64) (tag : BitVec 8)
    (addresses : Arm64Registers.PointerOrigins)
    (binding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (free : e.get _kprog_arm64_program_read = none)
    (symbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_read = some callee)
    (found : CC.Genv.findFunctPtr world.genv_genv callee = some (.Internal Arm64Program.f_kprog_arm64_program_read))
    (observed : Arm64EntryMemory.gpr frontier memory (.Vptr entry 0) 9 = some (value,.Vint (tag.setWidth 32)))
    (represented : Arm64Registers.ValueRep addresses value raw)
    (notStack : tag ≠ 4) (notReturn : tag ≠ 10) :
    InternalRun world 78 (.State procedure Arm64CiliumCallerConfigNextALU.lhs k e le memory)
      (.State procedure .Sskip k e (resultEnv le value) memory) := by
  have enter : InternalRun world 1
      (.State procedure Arm64CiliumCallerConfigNextALU.lhs k e le memory)
      (.State procedure call (.Kseq save k) e le memory) := by
    rw [source.1]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have ready : InternalRun world 1 (.State procedure call (.Kseq save k) e le memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_read)
        [.Vptr entry 0,.Vlong 9] (continuation e le k) memory) := by
    apply InternalRun.step
    · trivial
    · rw [source.2.1]
      apply CC.Step.call (tyargs := [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong])
        (tyres := CC.tulong) (cconv := CC.cc_default) (vf := .Vptr callee 0)
      · rfl
      · apply CC.doEvalExpr_sound
        simp only [CC.doEvalExpr,CC.lvalOfVar,free,symbol]
        rfl
      · apply CC.doEvalExprlist_sound
        simp only [CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,entryExpr,CC.lvalOfVar,binding]
        rfl
      · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,
          CC.Integers.MI.eq,CC.Integers.MI.zero] using found
      · rfl
    · exact .refl _
  have helper := Arm64RegisterReads.gpr_read_nonrelative_bound world layout addresses frontier entry 0
    (9 : Fin 31) memory (continuation e le k) value raw tag observed represented notStack notReturn
  have leave : InternalRun world 3 (.Returnstate value (continuation e le k) memory)
      (.State procedure .Sskip k e (resultEnv le value) memory) := by
    apply internalRun_of_steps
    all_goals simp only [steps,InternalPath,InternalState,CC.doStep,continuation,CC.callCont,CC.setOpttemp,
      resultEnv,source.2.2,CC.doEvalExpr,CC.PTree.gss,CC.E0,CC.Eapp,List.nil_append,true_and]
  simpa only [CC.callCont] using enter.trans (ready.trans (helper.trans leave))

theorem value (le : CC.TempEnv) (v : CC.Val) :
    (resultEnv le v).get ___a64_alu_lhs__1 = some v := CC.PTree.gss _ _ _

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextRead
