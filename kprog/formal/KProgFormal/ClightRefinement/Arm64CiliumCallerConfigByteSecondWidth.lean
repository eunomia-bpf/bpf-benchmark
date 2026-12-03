import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteNativeSecond

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondWidth
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
private noncomputable def widthType : CC.Ty := .Tfunction [CC.tuchar] CC.tuchar CC.cc_default

theorem source : Arm64CiliumCallerConfigByteCBZContinue.fallCall =
    .Scall (some _t'747) (.Evar _arm64_width_effective widthType)
      [.Econst_int (CC.Integers.Int.repr 1) CC.tuint] ∧
    Arm64CiliumCallerConfigByteCBZContinue.fallSet =
      .Sset ___a64_l_width__5 (.Ecast (.Etempvar _t'747 CC.tuchar) CC.tuchar) := ⟨rfl,rfl⟩
private noncomputable def widthCont (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'747) procedure e le (Arm64CiliumCallerConfigByteCBZContinue.fallCont k)
noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  (le.set _t'747 (.Vint (1#32))).set ___a64_l_width__5 (.Vint (1#32))
noncomputable def continuation (k : CC.Cont) : CC.Cont := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteCBZContinue.fallCont $(Lean.mkIdent `k))) none
    let first ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless first.isAppOfArity ``CC.Cont.Kseq 2 do throwError "actual second-width setter continuation changed"
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf first.getAppArgs[1]!)
    unless node.isAppOfArity ``CC.Cont.Kseq 2 do throwError "actual second-width body continuation changed"
    Lean.Elab.Tactic.closeMainGoal `actual_second_width_cont node.getAppArgs[1]!
private theorem absent : _arm64_width_effective ∉ CC.varNames procedure.fn_vars :=
  Arm64CiliumCallerConfigBytePrefix.width_absent
private theorem unshadowed {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) : e.get _arm64_width_effective = none := by
  cases entered with
  | intro _ _ _ allocated _ =>
    simpa only [CC.emptyEnv,CC.PTree.gempty] using CC.allocVariables_env_other allocated absent

/-- ORIGINAL second-byte width call executes only at its actual fallthrough
site. Original helper/return/cast derive width1 on SAME heap, preserving all
other live temps; no returned width/helperRun/provider-purity premise. -/
theorem execute {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 11
      (.State procedure Arm64CiliumCallerConfigByteCBZContinue.fallCall
        (Arm64CiliumCallerConfigByteCBZContinue.fallCont k) e le memory)
      (.State procedure Arm64CiliumCallerConfigByteCBZContinue.fallMemory (continuation k) e (resultEnv le) memory) := by
  obtain ⟨b,symbol,found⟩ := Arm64CiliumCallerLinkedMOVProgram.width_lookup
  have ready : InternalRun ge 1
      (.State procedure Arm64CiliumCallerConfigByteCBZContinue.fallCall
        (Arm64CiliumCallerConfigByteCBZContinue.fallCont k) e le memory)
      (.Callstate (.Internal f_arm64_width_effective) [.Vint 1] (widthCont e le k) memory) := by
    apply InternalRun.step
    · trivial
    · rw [source.1]
      apply CC.Step.call (tyargs := [CC.tuchar]) (tyres := CC.tuchar) (cconv := CC.cc_default) (vf := .Vptr b 0)
      · rfl
      · apply CC.doEvalExpr_sound
        simp only [CC.doEvalExpr,CC.lvalOfVar,unshadowed entered,symbol]
        rfl
      · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ rfl
      · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
      · rfl
    · exact .refl _
  have helper : InternalRun ge 6
      (.Callstate (.Internal f_arm64_width_effective) [CC.Val.Vint 1] (widthCont e le k) memory)
      (.Returnstate (CC.Val.Vint 1) (widthCont e le k) memory) := by
    have empty : (CC.PTree.empty : CC.Env).elements = [] := rfl
    have ids : _code ≠ _t'1 := by decide +kernel
    apply internalRun_of_steps
    all_goals
      simp [empty,ids,widthCont,CC.callCont,steps,InternalPath,InternalState,CC.doStep,CC.doFunctionEntry2,
        f_arm64_width_effective,CC.listNorepet,CC.varNames,CC.listDisjoint,CC.doAllocVariables,
        CC.bindParameterTemps,CC.createUndefTemps,CC.doEvalExpr,CC.typeof,CC.typeconv,
        CC.removeAttributes,CC.tattr,CC.tuchar,CC.tuint,CC.tint,
        CC.Cop.semBinaryOperation,CC.Cop.semCmp,CC.Cop.classifyCmp,
        CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,
        CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,
        CC.Cop.boolVal,CC.Cop.classifyBool,CC.Val.ofBool,
        CC.Integers.Int.cmpu,CC.Integers.MI.cmpu,CC.Integers.Int.eq,CC.Integers.MI.eq,
        CC.Integers.Int.zero,CC.Integers.Int.one,CC.Integers.MI.zero,CC.Integers.MI.one,
        CC.Integers.Int.repr,CC.Integers.MI.repr,CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,
        CC.Eapp,CC.E0,CC.Val.Vtrue,CC.Val.Vfalse,CC.blocksOfEnv,CC.emptyEnv,CC.Mem.freeList]
  have leave : InternalRun ge 4 (.Returnstate (.Vint 1) (widthCont e le k) memory)
      (.State procedure Arm64CiliumCallerConfigByteCBZContinue.fallMemory (continuation k) e (resultEnv le) memory) := by
    run_tac do
      for _ in [:4] do
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
        Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
        Lean.Elab.Tactic.evalTactic (← `(tactic|
          simp only [widthCont,Arm64CiliumCallerConfigByteCBZContinue.fallCont,source.2,
            CC.doStep,CC.doEvalExpr,CC.callCont,CC.setOpttemp,CC.PTree.gss] <;> rfl))
      Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))
  exact ready.trans (helper.trans leave)

theorem value (le : CC.TempEnv) :
    (resultEnv le).get ___a64_l_width__5 = some (.Vint (1#32)) := CC.PTree.gss _ _ _
theorem frame (le : CC.TempEnv) (id : CC.Ident) (notReturn : id ≠ _t'747) (notWidth : id ≠ ___a64_l_width__5) :
    (resultEnv le).get id = le.get id := by
  simp only [resultEnv,CC.PTree.gso _ _ _ _ notWidth.symm,CC.PTree.gso _ _ _ _ notReturn.symm]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondWidth
