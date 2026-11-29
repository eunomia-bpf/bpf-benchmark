import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVAllocation
import KProgFormal.ClightRefinement.Arm64CiliumCallerWidthPrefix

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVWidthPrefix
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private theorem resolved :
    (CC.Genv.findSymbol ge.genv_genv _arm64_width_effective).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some (.Internal f_arm64_width_effective) := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

/-- Resolve the actual helper in the current three-unit linked world. -/
theorem callee_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv _arm64_width_effective = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal f_arm64_width_effective) :=
  Option.bind_eq_some_iff.mp resolved

theorem unshadowed (m : CC.Mem) : (allocation m).1.get _arm64_width_effective = none :=
  Arm64CiliumCallerMOVAllocation.unshadowed m _arm64_width_effective
    (by decide +kernel : _arm64_width_effective ∉ CC.varNames procedure.fn_vars)

/-- The genuinely world-polymorphic mature proof executes the actual original call. -/
theorem call_ready {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 6
      (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 le memory)
      (.Callstate (.Internal f_arm64_width_effective) [.Vint (8#32)]
        (Arm64CiliumCallerWidthPrefix.callContinuation (m := m) le k) memory) :=
  Arm64CiliumCallerWidthPrefix.call_ready_in ge callee_lookup le k

/-- Original label0/call/helper/return-set,16source steps with the SAME heap. -/
theorem execute {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 16
      (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 le memory)
      (.State procedure Arm64CiliumCallerWidthPrefix.next
        (.Kloop1 Arm64CiliumCallerWidthPrefix.body .Sbreak (.Kseq Arm64CiliumCallerWidthPrefix.rest k))
        (allocation m).1 (Arm64CiliumCallerWidthPrefix.resultEnv le) memory) :=
  Arm64CiliumCallerWidthPrefix.execute_in ge callee_lookup le k

theorem result_width (le : CC.TempEnv) :
    (Arm64CiliumCallerWidthPrefix.resultEnv le).get ___a64_l_width = some (.Vint (8#32)) :=
  CC.PTree.gss _ _ _

theorem context_frame (le : CC.TempEnv) :
    (Arm64CiliumCallerWidthPrefix.resultEnv le).get _ctx = le.get _ctx := by
  unfold Arm64CiliumCallerWidthPrefix.resultEnv
  rw [CC.PTree.gso _ _ _ _ (by decide +kernel : ___a64_l_width ≠ _ctx),
    CC.PTree.gso _ _ _ _ (by decide +kernel : _t'133 ≠ _ctx)]

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVWidthPrefix
