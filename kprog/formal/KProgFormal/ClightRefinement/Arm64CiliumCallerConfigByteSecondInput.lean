import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFault

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondInput
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private noncomputable def setFault : CC.Stmt := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteSecondFault.continuation CC.emptyEnv
      (CC.PTree.empty : CC.TempEnv) (CC.Positive.ofNat 1) CC.Cont.Kstop)) none
    let call ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless call.isAppOfArity ``CC.Cont.Kcall 5 do throwError "actual second kind6 return continuation changed"
    let seq ← Lean.Meta.withTransparency .all (Lean.Meta.whnf call.getAppArgs[4]!)
    unless seq.isAppOfArity ``CC.Cont.Kseq 2 do throwError "actual second kind6 fault assignment absent"
    Lean.Elab.Tactic.closeMainGoal `actual_kind6_fault_assignment
      (← Lean.Meta.withTransparency .all (Lean.Meta.whnf seq.getAppArgs[0]!))
private theorem continuation_source (e : CC.Env) (le : CC.TempEnv) (cell : CC.Block) (k : CC.Cont) :
    Arm64CiliumCallerConfigByteSecondFault.continuation e le cell k =
      .Kcall (some _t'765) procedure e (Arm64CiliumCallerConfigByteSecondFault.resultEnv le cell)
        (.Kseq setFault (Arm64CiliumCallerConfigByteSecondTag.checkContinuation k)) := rfl
private theorem assignment_source : setFault = .Sset ___a64_fault_result__2
    (.Eunop .Onotbool (.Eunop .Onotbool (.Etempvar _t'765 CC.tulong) CC.tint) CC.tint) := rfl

noncomputable def resultEnv (le : CC.TempEnv) (cell : CC.Block) (answer : BitVec 64) : CC.TempEnv :=
  let returned := (Arm64CiliumCallerConfigByteSecondFault.resultEnv le cell).set _t'765 (CC.Val.Vlong answer)
  returned.set ___a64_fault_result__2 (CC.Val.Vint (if answer = (0#64) then 0 else 1))

private theorem double_not (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (answer : BitVec 64)
    (read : le.get _t'765 = some (CC.Val.Vlong answer)) :
    CC.doEvalExpr ge e le m
      (.Eunop .Onotbool (.Eunop .Onotbool (.Etempvar _t'765 CC.tulong) CC.tint) CC.tint) =
      some (CC.Val.Vint (if answer = (0#64) then 0 else 1)) := by
  by_cases zero : answer = (0#64)
  all_goals simp [CC.doEvalExpr,read,CC.typeof,CC.typeconv,CC.removeAttributes,CC.tattr,CC.tulong,CC.tint,
    CC.Cop.semUnaryOperation,CC.Cop.semNotbool,CC.Cop.boolVal,CC.Cop.classifyBool,
    CC.Val.ofBool,CC.Val.Vtrue,CC.Val.Vfalse,CC.Integers.Int64.eq,CC.Integers.Int64.zero,
    CC.Integers.Int.eq,CC.Integers.Int.zero,CC.Integers.Int.one,CC.Integers.MI.one,CC.Integers.MI.eq,CC.Integers.MI.zero,zero]

/-- Interpret both zero and nonzero actual scalar outcomes of the kind6 call.
The returned heap is arbitrary and remains the reached heap; the original
callee trace is retained by execute below. -/
theorem leave (e : CC.Env) (le : CC.TempEnv) (cell : CC.Block) (k : CC.Cont)
    (supplied : CC.Mem) (answer : BitVec 64) :
    InternalRun ge 3
      (.Returnstate (CC.Val.Vlong answer) (Arm64CiliumCallerConfigByteSecondFault.continuation e le cell k) supplied)
      (.State procedure .Sskip (Arm64CiliumCallerConfigByteSecondTag.checkContinuation k) e
        (resultEnv le cell answer) supplied) := by
  let returned := (Arm64CiliumCallerConfigByteSecondFault.resultEnv le cell).set _t'765 (CC.Val.Vlong answer)
  rw [continuation_source]
  refine InternalRun.step (mid := .State procedure .Sskip
    (.Kseq setFault (Arm64CiliumCallerConfigByteSecondTag.checkContinuation k)) e returned supplied)
    trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine InternalRun.step (mid := .State procedure setFault
    (Arm64CiliumCallerConfigByteSecondTag.checkContinuation k) e returned supplied)
    trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [assignment_source]
  refine InternalRun.step trivial ?_ (.refl _)
  apply CC.doStep_sound
  have observed := double_not e returned supplied answer (CC.PTree.gss _ _ _)
  simp only [CC.doStep,observed]
  rfl

/-- Actual second external execution, with its full observable trace and full post-memory.
No purity, frame, access-map identity, runtime availability or selected answer is asserted. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (cell : CC.Block) (k : CC.Cont)
    (before supplied : CC.Mem) (trace : CC.Trace) (answer : BitVec 64)
    (call : CC.externalCall Arm64OriginCache.inputEF (CC.Genv.toSenv ge.genv_genv)
      [CC.Val.Vint 6] before trace (CC.Val.Vlong answer) supplied) :
    CC.Star (CC.Step2 ge)
      (.Callstate Arm64OriginCache.inputFunction [CC.Val.Vint 6]
        (Arm64CiliumCallerConfigByteSecondFault.continuation e le cell k) before)
      trace (.State procedure .Sskip (Arm64CiliumCallerConfigByteSecondTag.checkContinuation k) e
        (resultEnv le cell answer) supplied) := by
  have external : CC.Star (CC.Step2 ge)
      (.Callstate Arm64OriginCache.inputFunction [CC.Val.Vint 6]
        (Arm64CiliumCallerConfigByteSecondFault.continuation e le cell k) before)
      trace (.Returnstate (CC.Val.Vlong answer)
        (Arm64CiliumCallerConfigByteSecondFault.continuation e le cell k) supplied) :=
    .step _ _ _ _ _ _ (.external_function _ _ _ _ _ _ _ _ _ _ call) (.refl _)
      (by simp [CC.E0,CC.Eapp])
  simpa only [CC.E0,CC.Eapp,List.append_nil] using star_trans external (leave e le cell k supplied answer).sound

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondInput
