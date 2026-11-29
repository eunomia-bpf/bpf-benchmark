import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteFault

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteInput
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

noncomputable def resultEnv (le : CC.TempEnv) (cell : CC.Block) (answer : BitVec 64) : CC.TempEnv :=
  let returned := (Arm64CiliumCallerConfigByteFault.resultEnv le cell).set _t'623 (CC.Val.Vlong answer)
  returned.set ___a64_fault_result__1 (CC.Val.Vint (if answer = 0 then 0 else 1))

/-- Interpret both zero and nonzero actual scalar outcomes of the kind6 call.
The returned heap is arbitrary and remains the reached heap; the original
callee trace is retained by execute below. -/
theorem leave (e : CC.Env) (le : CC.TempEnv) (cell : CC.Block) (k : CC.Cont)
    (supplied : CC.Mem) (answer : BitVec 64) :
    InternalRun ge 3
      (.Returnstate (CC.Val.Vlong answer) (Arm64CiliumCallerConfigByteFault.continuation e le cell k) supplied)
      (.State procedure .Sskip (Arm64CiliumCallerConfigBytePrefix.checkContinuation k) e
        (resultEnv le cell answer) supplied) := by
  have exec : steps ge 3
      (.Returnstate (CC.Val.Vlong answer) (Arm64CiliumCallerConfigByteFault.continuation e le cell k) supplied) =
      some (CC.E0,.State procedure .Sskip (Arm64CiliumCallerConfigBytePrefix.checkContinuation k) e
        (resultEnv le cell answer) supplied) := by
    by_cases zero : answer = 0
    all_goals simp [steps,Arm64CiliumCallerConfigByteFault.continuation,resultEnv,
      CC.doStep,CC.callCont,CC.setOpttemp,CC.doEvalExpr,CC.PTree.gss,CC.typeof,
      CC.Cop.semUnaryOperation,CC.Cop.semNotbool,CC.Cop.boolVal,CC.Cop.classifyBool,
      CC.Val.ofBool,CC.Integers.Int64.eq,CC.Integers.Int64.zero,
      CC.Integers.Int.eq,CC.Integers.Int.zero,CC.Integers.MI.eq,CC.Integers.MI.zero,
      zero,CC.E0,CC.Eapp]
  have internal : InternalPath ge 3
      (.Returnstate (CC.Val.Vlong answer) (Arm64CiliumCallerConfigByteFault.continuation e le cell k) supplied) := by
    simp [InternalPath,InternalState,CC.doStep,Arm64CiliumCallerConfigByteFault.continuation]
  exact internalRun_of_steps internal exec

/-- Actual external execution, with its full observable trace and full post-memory.
No purity, frame, access-map identity, runtime availability or selected answer is asserted. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (cell : CC.Block) (k : CC.Cont)
    (before supplied : CC.Mem) (trace : CC.Trace) (answer : BitVec 64)
    (call : CC.externalCall Arm64OriginCache.inputEF (CC.Genv.toSenv ge.genv_genv)
      [CC.Val.Vint 6] before trace (CC.Val.Vlong answer) supplied) :
    CC.Star (CC.Step2 ge)
      (.Callstate Arm64OriginCache.inputFunction [CC.Val.Vint 6]
        (Arm64CiliumCallerConfigByteFault.continuation e le cell k) before)
      trace (.State procedure .Sskip (Arm64CiliumCallerConfigBytePrefix.checkContinuation k) e
        (resultEnv le cell answer) supplied) := by
  have external : CC.Star (CC.Step2 ge)
      (.Callstate Arm64OriginCache.inputFunction [CC.Val.Vint 6]
        (Arm64CiliumCallerConfigByteFault.continuation e le cell k) before)
      trace (.Returnstate (CC.Val.Vlong answer)
        (Arm64CiliumCallerConfigByteFault.continuation e le cell k) supplied) :=
    .step _ _ _ _ _ _ (.external_function _ _ _ _ _ _ _ _ _ _ call) (.refl _)
      (by simp [CC.E0,CC.Eapp])
  simpa only [CC.E0,CC.Eapp,List.append_nil] using star_trans external (leave e le cell k supplied answer).sound

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteInput
