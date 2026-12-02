import KProgFormal.ClightRefinement.Arm64NumericProgramMerge2

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64NumericProgramSource
open Arm64NumericProgramMerge

noncomputable def types : List CC.CompositeDef :=
  (CC.Link.mergeComposites Arm64Producer.Binding.program.prog_types Arm64Numeric.prog.prog_types).get (by decide +kernel)
theorem types_source : CC.Link.mergeComposites Arm64Producer.Binding.program.prog_types Arm64Numeric.prog.prog_types = some types :=
  (Option.some_get (by decide +kernel)).symm

private theorem all_rows : CC.Link.mergeInto seed rows = some state2 := by
  have finish : CC.Link.mergeInto state2 (rows.drop 96) = some state2 := rfl
  have part2 := ClightLinkChunks.merge_slice rows 64 32 state1 state2 state2 state2_source finish
  have part1 := ClightLinkChunks.merge_slice rows 32 32 state0 state1 state2 state1_source part2
  exact ClightLinkChunks.merge_slice rows 0 32 seed state0 state2 state0_source part1

theorem definitions : CC.Link.mergeDefs Arm64Producer.Binding.program.prog_defs Arm64Numeric.prog.prog_defs = some state2.toList :=
  ClightLinkChunks.merge_from _ _ seed state2 seed_source all_rows

noncomputable def program : CC.Program := CC.mkprogram types state2.toList
  (Arm64Producer.Binding.program.prog_public ++ Arm64Numeric.prog.prog_public.filter
    (fun id => !Arm64Producer.Binding.program.prog_public.contains id)) Arm64Producer.Binding.program.prog_main

theorem wellformed : CC.compositesWellFormed program = true := by decide +kernel

theorem source : CC.Link.linkProgram Arm64Producer.Binding.program Arm64Numeric.prog = some program :=
  ClightLinkChunks.link_from _ _ types state2.toList types_source definitions wellformed

end KProgFormal.ClightRefinement.Arm64NumericProgramSource
