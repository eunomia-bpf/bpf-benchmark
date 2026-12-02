import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfFaultRun

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfFaultInput
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)

variable (world : CC.CGenv)
open Arm64CiliumCallerConfigHalfFaultRun (continuation resultEnv setFault setLoad)

/-- The flag computed by the original double negation of the scalar input. -/
def flag (answer : BitVec 64) : CC.Integers.Int := if answer = (0#64) then 0 else 1

noncomputable def afterEnv (tagCell : CC.Block) (le : CC.TempEnv) (answer : BitVec 64) : CC.TempEnv :=
  (((resultEnv tagCell le).set _t'1326 (CC.Val.Vlong answer)).set ___a64_fault_result__4
    (CC.Val.Vint (flag answer))).set ___a64_load_fault__2 (CC.Val.Vint (flag answer))

private theorem double_not (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (answer : BitVec 64)
    (read : le.get _t'1326 = some (CC.Val.Vlong answer)) :
    CC.doEvalExpr world e le m
      (.Eunop .Onotbool (.Eunop .Onotbool (.Etempvar _t'1326 CC.tulong) CC.tint) CC.tint) =
      some (CC.Val.Vint (flag answer)) := by
  by_cases zero : answer = (0#64)
  all_goals simp [flag,CC.doEvalExpr,read,CC.typeof,CC.typeconv,CC.removeAttributes,CC.tattr,CC.tulong,CC.tint,
    CC.Cop.semUnaryOperation,CC.Cop.semNotbool,CC.Cop.boolVal,CC.Cop.classifyBool,
    CC.Val.ofBool,CC.Val.Vtrue,CC.Val.Vfalse,CC.Integers.Int64.eq,CC.Integers.Int64.zero,
    CC.Integers.Int.eq,CC.Integers.Int.zero,CC.Integers.Int.one,CC.Integers.MI.one,CC.Integers.MI.eq,CC.Integers.MI.zero,zero]

/-- The actual scalar answer of the kind 6 call, whatever it is, sets the fault flag
and completes the original fault loop. -/
theorem leave (e : CC.Env) (tagCell : CC.Block) (le : CC.TempEnv) (k : CC.Cont)
    (supplied : CC.Mem) (answer : BitVec 64) :
    ∃ n, InternalRun world n
      (.Returnstate (CC.Val.Vlong answer) (continuation e tagCell le k) supplied)
      (.State procedure .Sskip k e (afterEnv tagCell le answer) supplied) := by
  have observed := double_not world e ((resultEnv tagCell le).set _t'1326 (CC.Val.Vlong answer)) supplied answer (CC.PTree.gss _ _ _)
  refine ⟨7,?_⟩
  run_tac do
    for i in [:7] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      if i == 2 then
        Lean.Elab.Tactic.evalTactic (← `(tactic|
          simp only [setFault,CC.doStep,CC.setOpttemp,$(Lean.mkIdent `observed):term] <;> rfl))
      else if i == 4 then
        Lean.Elab.Tactic.evalTactic (← `(tactic| simp only [setLoad,CC.doStep,CC.doEvalExpr,CC.PTree.gss] <;> rfl))
      else
        Lean.Elab.Tactic.evalTactic (← `(tactic| rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

/-- Actual external execution of the kind 6 input call with its full trace and post-memory. -/
theorem execute (e : CC.Env) (tagCell : CC.Block) (le : CC.TempEnv) (k : CC.Cont)
    (before supplied : CC.Mem) (trace : CC.Trace) (answer : BitVec 64)
    (call : CC.externalCall Arm64OriginCache.inputEF (CC.Genv.toSenv world.genv_genv)
      [CC.Val.Vint 6] before trace (CC.Val.Vlong answer) supplied) :
    CC.Star (CC.Step2 world)
      (.Callstate Arm64OriginCache.inputFunction [CC.Val.Vint 6] (continuation e tagCell le k) before)
      trace (.State procedure .Sskip k e (afterEnv tagCell le answer) supplied) := by
  have external : CC.Star (CC.Step2 world)
      (.Callstate Arm64OriginCache.inputFunction [CC.Val.Vint 6] (continuation e tagCell le k) before)
      trace (.Returnstate (CC.Val.Vlong answer) (continuation e tagCell le k) supplied) :=
    .step _ _ _ _ _ _ (.external_function _ _ _ _ _ _ _ _ _ _ call) (.refl _)
      (by simp [CC.E0,CC.Eapp])
  obtain ⟨n,run⟩ := leave world e tagCell le k supplied answer
  simpa only [CC.E0,CC.Eapp,List.append_nil] using star_trans external run.sound

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfFaultInput
