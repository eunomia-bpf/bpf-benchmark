import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedVectorPointerLoopValues
import KProgFormal.ClightRefinement.Arm64CiliumCallerVectorPointerLoopMemory

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedVectorPointerLoopMemory
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerHeaderSource (Header)
open Arm64CiliumCallerVectorSource (Storage)
open Arm64CiliumCallerVectorPointerLoopSource (pointerType assignment headerOffset slot header_slots)
open Arm64CiliumCallerVectorPointerLoopValues (headerPointerOffset vectorPointerOffset)
open Arm64CiliumCallerGPRFrames (localRead)

open Arm64CiliumCallerVectorPointerLoopMemory (Store store)

/-- A genuine assignment step consumes the SAME store, dynamic lvalue and RHS address. -/
theorem assign {m before : CC.Mem} (header : Header m) (vectors : Storage m)
    (high : Bool) (i : Fin 32) (access : before.access = (allocation m).2.access)
    (le : CC.TempEnv) (k : CC.Cont)
    (indexFound : le.get Arm64CiliumCallerUnit._i = some (.Vint (CC.Integers.Int.repr i.val))) :
    ∃ writes : Store header vectors before high i,
      InternalRun ge 1 (.State procedure (assignment high) k (allocation m).1 le before)
        (.State procedure .Sskip k (allocation m).1 le writes.after) := by
  obtain ⟨writes⟩ := store header vectors high i access
  have assigned : CC.doAssignLoc ge.genv_cenv pointerType before
      header.block (headerPointerOffset high i) .Full
      (.Vptr vectors.block (vectorPointerOffset high i)) = some writes.after := by
    simpa only [CC.doAssignLoc,
      (Arm64CiliumCallerVectorPointerLoopValues.assignment before high vectors.block
        (vectorPointerOffset high i)).1,
      CC.Mem.storev,(Arm64CiliumCallerVectorPointerLoopValues.offsets high i).1] using writes.stored
  have step : CC.Step2 ge (.State procedure (assignment high) k (allocation m).1 le before) CC.E0
      (.State procedure .Sskip k (allocation m).1 le writes.after) := by
    apply CC.Step.assign
    · exact CC.doEvalLvalue_sound _ _ _ _ _ _ _ _
        (Arm64CiliumCallerLinkedVectorPointerLoopValues.target_locations header le before high i indexFound)
    · exact CC.doEvalExpr_sound _ _ _ _ _ _
        (Arm64CiliumCallerLinkedVectorPointerLoopValues.source_values vectors le before high i indexFound)
    · exact (Arm64CiliumCallerVectorPointerLoopValues.assignment before high vectors.block
        (vectorPointerOffset high i)).2
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ assigned
  have internal : InternalState (.State procedure (assignment high) k (allocation m).1 le before) := by
    unfold assignment;trivial
  exact ⟨writes,.step internal step (.refl _)⟩


end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedVectorPointerLoopMemory
