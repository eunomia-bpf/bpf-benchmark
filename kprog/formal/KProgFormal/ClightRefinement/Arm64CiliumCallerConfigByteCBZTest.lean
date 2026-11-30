import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZRead

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZTest
open Arm64CiliumCallerLinkedMOVProgram (ge)
noncomputable def handler : CC.Function := Arm64Numeric.f_kprog_arm64_branch_test
private noncomputable def body : CC.Stmt := by
  run_tac do
    let term ← Lean.Elab.Term.elabTerm (← `(handler.fn_body)) none
    Lean.Elab.Tactic.closeMainGoal `actual_cbz_test_body (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private theorem body_source : handler.fn_body = body := rfl
private theorem names : CC.listNorepet (CC.varNames handler.fn_vars) ∧
    CC.listNorepet (CC.varNames handler.fn_params) ∧
    CC.listDisjoint (CC.varNames handler.fn_params) (CC.varNames handler.fn_temps) := by decide +kernel
private theorem vars : handler.fn_vars = [] := rfl
private theorem params : handler.fn_params =
    [(Arm64Numeric._kind,CC.tulong),(Arm64Numeric._value,CC.tulong),(Arm64Numeric._bit,CC.tulong)] := rfl
private theorem result_type : handler.fn_return = CC.tint := rfl
private theorem empty_elements : (CC.PTree.empty : CC.Env).elements = [] := rfl

def answer (byte : BitVec 8) : BitVec 32 := if byte = 0#8 then 1#32 else 0#32
private theorem comparison_sem : ∀ byte : BitVec 8,
    CC.Cop.semCmp .Ceq (.Vlong (byte.setWidth 64)) CC.tulong
      (.Vint (CC.Integers.Int.repr 0)) CC.tint CC.Mem.empty = some (.Vint (answer byte)) := by decide +kernel
private theorem comparison (memory : CC.Mem) (cenv : CC.CompositeEnv) (byte : BitVec 8) :
    CC.Cop.semBinaryOperation cenv .Oeq (.Vlong (byte.setWidth 64)) CC.tulong
      (.Vint (CC.Integers.Int.repr 0)) CC.tint memory = some (.Vint (answer byte)) := by
  change CC.Cop.semCmp .Ceq (.Vlong (byte.setWidth 64)) CC.tulong
    (.Vint (CC.Integers.Int.repr 0)) CC.tint memory = _
  exact comparison_sem byte

private theorem comparison_step (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (byte : BitVec 8)
    (read : le.get Arm64Numeric.___kprog_a64_br_value = some (.Vlong (byte.setWidth 64))) :
    CC.Step2 ge (.State handler
      (.Sset Arm64Numeric.___kprog_a64_br_taken
        (.Ebinop .Oeq (.Etempvar Arm64Numeric.___kprog_a64_br_value CC.tulong)
          (.Econst_int (CC.Integers.Int.repr 0) CC.tint) CC.tint)) k CC.emptyEnv le memory) CC.E0
      (.State handler .Sskip k CC.emptyEnv
        (le.set Arm64Numeric.___kprog_a64_br_taken (.Vint (answer byte))) memory) := by
  apply CC.Step.set
  apply CC.doEvalExpr_sound
  simp only [CC.doEvalExpr,read,CC.typeof,comparison]

/-- Execute the ORIGINAL three-argument kind0 helper for every defined input
byte and BOTH zero/nonzero outcomes. Its actual comparison derives the returned
int; no native register match, selected answer or helper Run is supplied. -/
theorem execute (memory : CC.Mem) (k : CC.Cont) (byte : BitVec 8) :
    InternalRun ge 29
      (.Callstate (.Internal handler) [.Vlong (0#64),.Vlong (byte.setWidth 64),.Vlong (0#64)] k memory)
      (.Returnstate (.Vint (answer byte)) (CC.callCont k) memory) := by
  by_cases yes : byte = 0#8
  all_goals
    run_tac do
      for index in [:29] do
        let target ← Lean.Elab.Tactic.getMainTarget
        let state ← Lean.instantiateMVars target.getAppArgs[2]!
        if state.isAppOfArity ``CC.State.State 6 then
          let statement ← Lean.Meta.withTransparency .all (Lean.Meta.whnf state.getAppArgs[1]!)
          Lean.logInfo m!"actual original op0 step {index}: {statement}"
        else Lean.logInfo m!"actual original op0 step {index}: {state.getAppFn}"
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
        Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
        if index == 19 then
          Lean.Elab.Tactic.evalTactic (← `(tactic| apply comparison_step _ _ _ $(Lean.mkIdent `byte)))
          Lean.Elab.Tactic.evalTactic (← `(tactic| simp +decide only [CC.PTree.gss,CC.PTree.gso,($(Lean.mkIdent `yes))]))
          continue
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
        Lean.Elab.Tactic.evalTactic (← `(tactic|
          simp +decide only [body_source,body,CC.doStep,CC.doFunctionEntry2,names,vars,params,
            CC.doAllocVariables,CC.bindParameterTemps,CC.emptyEnv,CC.PTree.gss,CC.PTree.gso,
            CC.doEvalExpr,CC.typeof,comparison,answer,($(Lean.mkIdent `yes)),
            CC.Cop.semSwitchArg,CC.Cop.classifySwitch,CC.selectSwitch,CC.selectSwitchCase,
            CC.selectSwitchDefault,CC.seqOfLabeledStatement,
            CC.Cop.semBinaryOperation,CC.Cop.semAnd,CC.Cop.semCmp,CC.Cop.classifyCmp,
            CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,
            CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,CC.Cop.castIntLong,
            CC.typeconv,CC.removeAttributes,CC.tattr,CC.tuint,CC.tint,CC.tulong,CC.Archi.ptr64,
            CC.Integers.Int64.and,CC.Integers.MI.and,CC.Integers.Int64.cmpu,CC.Integers.MI.cmpu,
            CC.Integers.Int64.eq,CC.Integers.MI.eq,CC.Integers.Int64.unsigned,CC.Integers.MI.unsigned,
            CC.Val.ofBool,CC.Val.Vtrue,CC.Val.Vfalse,CC.blocksOfEnv,CC.Mem.freeList,
            empty_elements,result_type,CC.E0,CC.Eapp,List.nil_append,List.append_nil,
            ite_true,ite_false,eq_self,Bool.false_eq_true,Bool.true_eq_false] <;> rfl))
      Lean.Elab.Tactic.evalTactic (← `(tactic| simp only [answer,($(Lean.mkIdent `yes)),ite_true,ite_false]; exact InternalRun.refl _))

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZTest
