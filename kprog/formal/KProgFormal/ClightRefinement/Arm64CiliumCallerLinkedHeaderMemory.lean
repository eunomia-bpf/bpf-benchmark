import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderSource
import KProgFormal.ClightRefinement.Arm64CiliumCallerHeaderMemory

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderMemory
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources declaration row pointerOffset)
open Arm64CiliumCallerHeaderMemory (Store store)

/-- Execute the original sequence/assignment/skip visit with that SAME store. -/
theorem visit {m before : CC.Mem} (header : Header m) (sources : Sources m) (i : Fin 12)
    (access : before.access = (allocation m).2.access)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) :
    ∃ writes : Store header sources before i,
      InternalRun ge 3 (.State procedure (.Ssequence (row i) rest) k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le writes.after) := by
  obtain ⟨writes⟩ := store header sources i access
  have assigned : CC.doAssignLoc ge.genv_cenv (declaration i).ty before
      header.block (pointerOffset i) .Full (.Vptr (sources.block i) 0) = some writes.after := by
    simpa only [CC.doAssignLoc,(Arm64CiliumCallerHeaderSource.modes (sources.block i) before i).1,
      CC.Mem.storev,Arm64CiliumCallerHeaderSource.offsets] using writes.stored
  have step : CC.Step2 ge (.State procedure (row i) (.Kseq rest k) (allocation m).1 le before) CC.E0
      (.State procedure .Sskip (.Kseq rest k) (allocation m).1 le writes.after) := by
    apply CC.Step.assign
    · exact CC.doEvalLvalue_sound _ _ _ _ _ _ _ _
        (Arm64CiliumCallerLinkedHeaderSource.target_locations header le before i)
    · exact CC.doEvalExpr_sound _ _ _ _ _ _
        (Arm64CiliumCallerLinkedHeaderSource.source_values sources le before i)
    · exact (Arm64CiliumCallerHeaderSource.modes (sources.block i) before i).2
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ assigned
  have internal : InternalState (.State procedure (row i) (.Kseq rest k) (allocation m).1 le before) := by
    unfold row;trivial
  refine ⟨writes,?_⟩
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step internal step (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderMemory
