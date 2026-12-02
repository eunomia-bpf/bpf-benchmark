import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextALU
import KProgFormal.Clight.Arm64Numeric

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextImmediate
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)

private structure Parts where
  body : CC.Stmt
  call : CC.Stmt
  choice : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (value : Lean.Expr) (name : Lean.Name) (arity : Nat) : Lean.MetaM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf value)
      unless node.isAppOfArity name arity do throwError "actual label34 immediate-source loop changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigNextALU.rhs)) none
    let loop ← peel original ``CC.Stmt.Sloop 2
    let sequence ← peel loop[0]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_next_immediate_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[loop[0]!,sequence[0]!,sequence[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_next_immediate_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def body : CC.Stmt := by run_tac cache (← `(parts.body))
noncomputable def call : CC.Stmt := by run_tac cache (← `(parts.call))
noncomputable def choice : CC.Stmt := by run_tac cache (← `(parts.choice))
private noncomputable def selectorType : CC.Ty := .Tfunction [CC.tulong] CC.tuchar CC.cc_default

theorem source : Arm64CiliumCallerConfigNextALU.rhs = .Sloop body .Sbreak ∧
    body = .Ssequence call choice ∧
    call = .Scall (some _t'1452) (.Evar _kprog_arm64_alu_source selectorType)
      [.Econst_int (6#32) CC.tuint] := ⟨rfl,rfl,rfl⟩

private theorem selector_executes (world : CC.CGenv) (m : CC.Mem) (k : CC.Cont) :
    steps world 20 (.Callstate (.Internal Arm64Numeric.f_kprog_arm64_alu_source) [.Vlong (6#64)] k m) =
      some (CC.E0, .Returnstate (.Vint (1#32)) (CC.callCont k) m) ∧
    InternalPath world 20 (.Callstate (.Internal Arm64Numeric.f_kprog_arm64_alu_source) [.Vlong (6#64)] k m) := by
  have empty : (CC.PTree.empty : CC.Env).elements = [] := rfl
  simp +decide [steps, InternalPath, InternalState, CC.doStep, CC.doFunctionEntry2,
    Arm64Numeric.f_kprog_arm64_alu_source, CC.doAllocVariables, CC.bindParameterTemps,
    CC.createUndefTemps, CC.PTree.gso, CC.doEvalExpr, CC.doEvalLvalue, CC.selectSwitch, CC.selectSwitchCase, CC.selectSwitchDefault, CC.seqOfLabeledStatement, CC.Cop.semSwitchArg, CC.Cop.classifySwitch, CC.Integers.Int64.unsigned, CC.typeof, CC.typeconv,
    CC.removeAttributes, CC.tattr,
    CC.Cop.semBinaryOperation, CC.Cop.semCmp, CC.Cop.classifyCmp, CC.Cop.semBinarith,
    CC.Cop.classifyBinarith, CC.Cop.binarithType, CC.Cop.semCast, CC.Cop.classifyCast,
    CC.Cop.castIntInt, CC.Cop.castIntLong, CC.Cop.boolVal, CC.Cop.classifyBool,
    CC.Val.ofBool, CC.Val.Vtrue, CC.Val.Vfalse,
    CC.Integers.Int64.cmpu, CC.Integers.Int64.eq, CC.Integers.MI.cmpu,
    CC.Integers.Int.eq, CC.Integers.Int.zero, CC.Integers.Int.one,
    CC.Integers.MI.zero, CC.Integers.MI.one, CC.Integers.MI.eq,
    CC.Integers.Int.repr, CC.Integers.Int64.repr, CC.Integers.MI.repr,
    CC.Integers.Int.unsigned, CC.Integers.MI.unsigned,
    CC.Integers.Int.zero_ext, CC.Integers.MI.zero_ext, CC.tuchar, CC.tptr, CC.tint, CC.tuint, CC.tlong, CC.tulong,
    CC.blocksOfEnv, CC.Mem.freeList, CC.emptyEnv, CC.E0, CC.Eapp, empty]


/-- The actual Numeric C selector chooses the immediate for opcode6. -/
theorem selector (world : CC.CGenv) (m : CC.Mem) (k : CC.Cont) :
    InternalRun world 20
      (.Callstate (.Internal Arm64Numeric.f_kprog_arm64_alu_source) [.Vlong (6#64)] k m)
      (.Returnstate (.Vint (1#32)) (CC.callCont k) m) := by
  have run := selector_executes world m k
  exact internalRun_of_steps run.2 run.1


noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  (le.set _t'1452 (.Vint 1)).set ___a64_alu_rhs__1 (.Vlong 34)
noncomputable def continuation (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'1452) procedure e le (.Kseq choice (.Kloop1 body .Sbreak k))

/-- The real opcode6 selector call returns1 and chooses the original immediate
34 assignment. The unselected register/modifier path remains in the source. -/
theorem execute (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (k : CC.Cont) (callee : CC.Block)
    (free : e.get _kprog_arm64_alu_source = none)
    (symbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_alu_source = some callee)
    (found : CC.Genv.findFunctPtr world.genv_genv callee = some (.Internal Arm64Numeric.f_kprog_arm64_alu_source)) :
    InternalRun world 29 (.State procedure Arm64CiliumCallerConfigNextALU.rhs k e le memory)
      (.State procedure .Sskip k e (resultEnv le) memory) := by
  have enter : InternalRun world 2
      (.State procedure Arm64CiliumCallerConfigNextALU.rhs k e le memory)
      (.State procedure call (.Kseq choice (.Kloop1 body .Sbreak k)) e le memory) := by
    rw [source.1]
    apply InternalRun.step
    · trivial
    · exact CC.doStep_sound _ _ _ _ rfl
    · rw [source.2.1]
      exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have ready : InternalRun world 1
      (.State procedure call (.Kseq choice (.Kloop1 body .Sbreak k)) e le memory)
      (.Callstate (.Internal Arm64Numeric.f_kprog_arm64_alu_source) [.Vlong 6]
        (continuation e le k) memory) := by
    apply InternalRun.step
    · trivial
    · rw [source.2.2]
      apply CC.Step.call (tyargs := [CC.tulong]) (tyres := CC.tuchar)
        (cconv := CC.cc_default) (vf := .Vptr callee 0)
      · rfl
      · apply CC.doEvalExpr_sound
        simp only [CC.doEvalExpr,CC.lvalOfVar,free,symbol]
        rfl
      · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ rfl
      · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,
          CC.Integers.MI.eq,CC.Integers.MI.zero] using found
      · rfl
    · exact .refl _
  have helper := selector world memory (continuation e le k)
  have leave : InternalRun world 6 (.Returnstate (.Vint 1) (continuation e le k) memory)
      (.State procedure .Sskip k e (resultEnv le) memory) := by
    apply internalRun_of_steps
    all_goals simp +decide [steps,InternalPath,InternalState,CC.doStep,continuation,CC.callCont,CC.setOpttemp,
      resultEnv,choice,CC.doEvalExpr,CC.PTree.gss,CC.typeof,CC.typeconv,CC.removeAttributes,CC.tattr,CC.Cop.boolVal,CC.Cop.classifyBool,
      CC.tuchar,CC.tint,CC.tulong,CC.Cop.semCast,CC.Cop.classifyCast,CC.Integers.Int.eq,CC.Integers.MI.eq,
      CC.Integers.Int.zero,CC.Integers.MI.zero,CC.E0,CC.Eapp] <;> rfl
  simpa only [CC.callCont] using enter.trans (ready.trans (helper.trans leave))

theorem value (le : CC.TempEnv) :
    (resultEnv le).get ___a64_alu_rhs__1 = some (.Vlong 34) := CC.PTree.gss _ _ _

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextImmediate
