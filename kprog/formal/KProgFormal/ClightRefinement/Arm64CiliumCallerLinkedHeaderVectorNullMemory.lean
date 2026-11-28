import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderVectorNullSource
import KProgFormal.ClightRefinement.Arm64CiliumCallerHeaderVectorNullMemory

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderVectorNullMemory
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerHeaderSource (Header)
open Arm64CiliumCallerHeaderVectorNullSource (pointerType row pointerOffset)
open Arm64CiliumCallerHeaderVectorNullMemory (Store store)

/-- The original sequence/assign/skip visit consumes that SAME genuine NULL store. -/
theorem visit {m before : CC.Mem} (header : Header m) (i : Fin 64)
    (access : before.access = (allocation m).2.access)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) :
    ∃ writes : Store header before i,
      InternalRun ge 3 (.State procedure (.Ssequence (row i) rest) k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le writes.after) := by
  obtain ⟨writes⟩ := store header i access
  have assigned : CC.doAssignLoc ge.genv_cenv pointerType before
      header.block (pointerOffset i) .Full (.Vlong (0#64)) = some writes.after := by
    simpa only [CC.doAssignLoc,(Arm64CiliumCallerHeaderVectorNullSource.assignment before).1,
      CC.Mem.storev,Arm64CiliumCallerHeaderVectorNullSource.offsets] using writes.stored
  have step : CC.Step2 ge (.State procedure (row i) (.Kseq rest k) (allocation m).1 le before) CC.E0
      (.State procedure .Sskip (.Kseq rest k) (allocation m).1 le writes.after) := by
    apply CC.Step.assign
    · exact CC.doEvalLvalue_sound _ _ _ _ _ _ _ _
        (Arm64CiliumCallerLinkedHeaderVectorNullSource.target_locations header le before i)
    · exact CC.doEvalExpr_sound _ _ _ _ _ _
        (Arm64CiliumCallerLinkedHeaderVectorNullSource.rhs_value before (allocation m).1 le)
    · exact (Arm64CiliumCallerHeaderVectorNullSource.assignment before).2
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ assigned
  have internal : InternalState (.State procedure (row i) (.Kseq rest k) (allocation m).1 le before) := by
    unfold row;trivial
  refine ⟨writes,?_⟩
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step internal step (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderVectorNullMemory
