import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFaultWrite

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFaultLeave
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

/-- A reached fault flag skips the current post-index body and leaves both source loops. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (fault : le.get ___a64_load_fault__1 = some (.Vint (1#32))) :
    InternalRun ge 8
      (.State procedure .Sskip ((.Kseq Arm64CiliumCallerConfigByteSecondWriterCall.post
          (Arm64CiliumCallerConfigByteSecondWriterCall.tail k))) e le memory)
      (.State procedure (.Sgoto _arm64_l_20)
        (.Kseq Arm64CiliumCallerConfigByteSecondPost.rest
          (Arm64CiliumCallerConfigByteCBZContinue.outer (CC.callCont k))) e le memory) := by
  refine InternalRun.step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine InternalRun.step (mid := .State procedure .Sskip
    (Arm64CiliumCallerConfigByteSecondWriterCall.tail k) e le memory) trivial ?_ ?_
  · apply CC.doStep_sound
    change CC.doStep ge (.State procedure _ _ e le memory) = _
    simp only [(Arm64CiliumCallerConfigByteSecondPost.source k).1,CC.doStep,CC.doEvalExpr,fault]
    rfl
  run_tac do
    for _ in [:6] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic| rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFaultLeave
