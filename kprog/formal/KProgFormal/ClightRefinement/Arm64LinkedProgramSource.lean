import KProgFormal.Clight.Arm64Entry
import KProgFormal.Clight.Arm64Program
import KProgFormal.ClightRefinement.Arm64ProducerLinkMerge1
import Lean

set_option Elab.async false
set_option maxRecDepth 4096

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64LinkedProgramSource

/-- The complete composite merge comes from the imported linker. -/
def types : List CC.CompositeDef :=
  (CC.Link.mergeComposites Arm64Program.composites Arm64Entry.composites).get (by decide +kernel)

theorem composites : CC.Link.mergeComposites Arm64Program.prog.prog_types Arm64Entry.prog.prog_types =
    some types := by
  exact (Option.some_get (x := CC.Link.mergeComposites Arm64Program.composites Arm64Entry.composites) (by decide +kernel)).symm

private theorem all_rows : CC.Link.mergeInto Arm64ProducerLinkMerge.seed Arm64Entry.global_definitions =
    some Arm64ProducerLinkMerge.state1 := by
  have finish : CC.Link.mergeInto Arm64ProducerLinkMerge.state1
      (Arm64Entry.global_definitions.drop 64) = some Arm64ProducerLinkMerge.state1 := rfl
  have last := ClightLinkChunks.merge_slice Arm64Entry.global_definitions 32 32
    Arm64ProducerLinkMerge.state0 Arm64ProducerLinkMerge.state1 Arm64ProducerLinkMerge.state1
    Arm64ProducerLinkMerge.state1_source finish
  exact ClightLinkChunks.merge_slice Arm64Entry.global_definitions 0 32
    Arm64ProducerLinkMerge.seed Arm64ProducerLinkMerge.state0 Arm64ProducerLinkMerge.state1
    Arm64ProducerLinkMerge.state0_source last

private theorem result_source : Arm64ProducerLinkMerge.state1.toList =
    Arm64Program.global_definitions ++ Arm64Entry.global_definitions.drop 58 := by
  run_tac ClightLinkChunks.equality

/-- Every original program row remains in order, followed by the five original
entry functions, through independently checked complete source slices. -/
theorem definitions : CC.Link.mergeDefs Arm64Program.prog.prog_defs Arm64Entry.prog.prog_defs =
    some (Arm64Program.global_definitions ++ Arm64Entry.global_definitions.drop 58) := by
  exact (ClightLinkChunks.merge_from _ _ _ _
    Arm64ProducerLinkMerge.seed_source all_rows).trans (congrArg some result_source)

end KProgFormal.ClightRefinement.Arm64LinkedProgramSource

end
