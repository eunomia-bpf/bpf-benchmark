import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderTailValues
import KProgFormal.ClightRefinement.Arm64CiliumCallerHeaderTailMemory

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderTailMemory
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerHeaderSource (Header)
open Arm64CiliumCallerHeaderTailSource (site row chunk pointerOffset)
open Arm64CiliumCallerHeaderTailValues (Storage prevalue value)
open Arm64CiliumCallerHeaderTailMemory (Store store)

/-- Original sequence/assign/skip consumes that SAME typed store and RHS value. -/
theorem visit {m before : CC.Mem} (header : Header m) (resource : Storage m) (i : Fin 16)
    (access : before.access = (allocation m).2.access)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) :
    ∃ writes : Store header resource before i,
      InternalRun ge 3 (.State procedure (.Ssequence (row i) rest) k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le writes.after) := by
  obtain ⟨writes⟩ := store header resource i access
  have assigned : CC.doAssignLoc ge.genv_cenv (site i).ty before
      header.block (pointerOffset i) .Full (value resource i) = some writes.after := by
    simpa only [CC.doAssignLoc,(Arm64CiliumCallerHeaderTailSource.layout.2.2 i).2.1,
      CC.Mem.storev,Arm64CiliumCallerHeaderTailSource.offsets] using writes.stored
  have step : CC.Step2 ge (.State procedure (row i) (.Kseq rest k) (allocation m).1 le before) CC.E0
      (.State procedure .Sskip (.Kseq rest k) (allocation m).1 le writes.after) := by
    apply CC.Step.assign
    · exact CC.doEvalLvalue_sound _ _ _ _ _ _ _ _
        (Arm64CiliumCallerLinkedHeaderTailSource.target_locations header le before i)
    · exact CC.doEvalExpr_sound _ _ _ _ _ _
        (Arm64CiliumCallerLinkedHeaderTailValues.source_values resource le before i)
    · exact (Arm64CiliumCallerHeaderTailValues.casts resource before i).1
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ assigned
  have internal : InternalState (.State procedure (row i) (.Kseq rest k) (allocation m).1 le before) := by
    unfold row;trivial
  refine ⟨writes,?_⟩
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step internal step (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderTailMemory
