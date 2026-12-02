import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextALU
import KProgFormal.ClightRefinement.Arm64RegisterReads

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextTag
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)

private structure Parts where
  call : CC.Stmt
  save : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigNextALU.tag)) none
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual label34 tag sequence changed"
    Lean.Elab.Tactic.closeMainGoal `actual_next_tag_parts
      (← Lean.Meta.mkAppM ``Parts.mk node.getAppArgs)
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_next_tag_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def call : CC.Stmt := by run_tac cache (← `(parts.call))
noncomputable def save : CC.Stmt := by run_tac cache (← `(parts.save))
private noncomputable def readerType : CC.Ty := .Tfunction
  [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong] CC.tuint CC.cc_default
private noncomputable def entryExpr : CC.Expr := .Eaddrof
  (.Evar ___a64_entry (.Tstruct _kprog_arm64_entry CC.noattr)) (CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr))

theorem source : Arm64CiliumCallerConfigNextALU.tag = .Ssequence call save ∧
    call = .Scall (some _t'1453) (.Evar _kprog_arm64_program_tag readerType)
      [entryExpr,.Econst_int (9#32) CC.tuint] ∧
    save = .Sset ___a64_alu_src_tag__1 (.Ecast (.Etempvar _t'1453 CC.tuint) CC.tuchar) := ⟨rfl,rfl,rfl⟩

noncomputable def resultEnv (le : CC.TempEnv) (tag : BitVec 8) : CC.TempEnv :=
  (le.set _t'1453 (.Vint (tag.setWidth 32))).set ___a64_alu_src_tag__1 (.Vint (tag.setWidth 32))
noncomputable def continuation (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'1453) procedure e le (.Kseq save k)

/-- The actual label34 tag call traverses the current entry's real table,
slot and tag byte through the complete support-unit reader, then casts the
same byte into the original ALU-source-tag temporary. -/
theorem execute (world : CC.CGenv) (layout : Arm64RegisterReads.GprLayout world)
    (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (entry callee table cell : CC.Block) (tag : BitVec 8)
    (binding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (free : e.get _kprog_arm64_program_tag = none)
    (symbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_tag = some callee)
    (found : CC.Genv.findFunctPtr world.genv_genv callee = some (.Internal Arm64Program.f_kprog_arm64_program_tag))
    (header : CC.Mem.load .Mint64 memory entry 8 = some (.Vptr table 0))
    (slot : CC.Mem.load .Mint64 memory table 72 = some (.Vptr cell 0))
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint (tag.setWidth 32))) :
    InternalRun world 33 (.State procedure Arm64CiliumCallerConfigNextALU.tag k e le memory)
      (.State procedure .Sskip k e (resultEnv le tag) memory) := by
  have enter : InternalRun world 1
      (.State procedure Arm64CiliumCallerConfigNextALU.tag k e le memory)
      (.State procedure call (.Kseq save k) e le memory) := by
    rw [source.1]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have ready : InternalRun world 1 (.State procedure call (.Kseq save k) e le memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_tag)
        [.Vptr entry 0,.Vlong 9] (continuation e le k) memory) := by
    apply InternalRun.step
    · trivial
    · rw [source.2.1]
      apply CC.Step.call (tyargs := [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong])
        (tyres := CC.tuint) (cconv := CC.cc_default) (vf := .Vptr callee 0)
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
  have helper := Arm64RegisterReads.gpr_tag_bound world layout (9 : Fin 31)
    entry table cell 0 0 0 memory (continuation e le k) tag header slot stored
  have mask : tag.setWidth 32 &&& (255#32) = tag.setWidth 32 := by
    change tag.setWidth 32 &&& (BitVec.allOnes 8).setWidth 32 = tag.setWidth 32
    rw [← BitVec.setWidth_and,BitVec.and_allOnes]
  have byteCast : CC.Cop.semCast (.Vint (tag.setWidth 32)) CC.tuint CC.tuchar memory =
      some (.Vint (tag.setWidth 32)) := by
    simpa [CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,CC.tuchar,CC.tuint,
      CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext] using
      congrArg (fun v => some (CC.Val.Vint v)) mask
  have leave : InternalRun world 3 (.Returnstate (.Vint (tag.setWidth 32)) (continuation e le k) memory)
      (.State procedure .Sskip k e (resultEnv le tag) memory) := by
    apply internalRun_of_steps
    all_goals simp only [steps,InternalPath,InternalState,CC.doStep,continuation,CC.callCont,CC.setOpttemp,
      resultEnv,source.2.2,CC.doEvalExpr,CC.typeof,CC.PTree.gss,byteCast,CC.E0,CC.Eapp,List.nil_append,true_and]
  simpa only [CC.callCont] using enter.trans (ready.trans (helper.trans leave))

theorem value (le : CC.TempEnv) (tag : BitVec 8) :
    (resultEnv le tag).get ___a64_alu_src_tag__1 = some (.Vint (tag.setWidth 32)) := CC.PTree.gss _ _ _

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextTag
