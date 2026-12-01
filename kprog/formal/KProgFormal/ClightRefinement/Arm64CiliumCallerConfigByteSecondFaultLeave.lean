import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFaultWrite

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFaultLeave
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

/-- Leave the ORIGINAL fault-break sequence and two source loops. The outer
continuation is the actual label1c caller tail through callCont k; it is not
replaced by an independent k. All seven steps are control transitions on the
SAME reached heap and temporaries, with no supplied completed exit Run. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 7
      (.State procedure .Sskip (Arm64CiliumCallerConfigByteSecondExit.faultContinuation k) e le memory)
      (.State procedure (.Sgoto _arm64_l_20)
        (.Kseq Arm64CiliumCallerConfigByteSecondPost.rest
          (Arm64CiliumCallerConfigByteCBZContinue.outer (CC.callCont k))) e le memory) := by
  run_tac do
    for _ in [:7] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic| rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFaultLeave
