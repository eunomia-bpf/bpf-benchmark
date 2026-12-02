import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge5

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedSource
open Arm64CiliumCallerLinkedMerge

noncomputable def types : List CC.CompositeDef :=
  (CC.Link.mergeComposites Arm64CiliumCallerUnit.prog.prog_types right.prog_types).get (by decide +kernel)

theorem types_source : CC.Link.mergeComposites Arm64CiliumCallerUnit.prog.prog_types right.prog_types = some types :=
  (Option.some_get (by decide +kernel)).symm

private theorem all_rows : CC.Link.mergeInto seed rows = some state5 := by
  have finish : CC.Link.mergeInto state5 (rows.drop 192) = some state5 := rfl
  have part5 := ClightLinkChunks.merge_slice rows 160 32 state4 state5 state5 state5_source finish
  have part4 := ClightLinkChunks.merge_slice rows 128 32 state3 state4 state5 state4_source part5
  have part3 := ClightLinkChunks.merge_slice rows 96 32 state2 state3 state5 state3_source part4
  have part2 := ClightLinkChunks.merge_slice rows 64 32 state1 state2 state5 state2_source part3
  have part1 := ClightLinkChunks.merge_slice rows 32 32 state0 state1 state5 state1_source part2
  have part0 := ClightLinkChunks.merge_slice rows 0 32 seed state0 state5 state0_source part1
  exact part0

theorem definitions : CC.Link.mergeDefs Arm64CiliumCallerUnit.prog.prog_defs right.prog_defs = some state5.toList :=
  ClightLinkChunks.merge_from _ _ seed state5 seed_source all_rows

noncomputable def program : CC.Program := CC.mkprogram types state5.toList
  (Arm64CiliumCallerUnit.prog.prog_public ++ right.prog_public.filter
    (fun id => !Arm64CiliumCallerUnit.prog.prog_public.contains id)) Arm64CiliumCallerUnit.prog.prog_main

theorem wellformed : CC.compositesWellFormed program = true := by decide +kernel

/-- Assemble the same original linker from its independently checked source slices. -/
theorem source : CC.Link.linkProgramRenaming Arm64CiliumCallerUnit.prog Arm64Program.prog = some program := by
  rw [CC.Link.linkProgramRenaming,Arm64CiliumCallerLinkedProgram.renaming_source]
  exact ClightLinkChunks.link_from _ _ types state5.toList types_source definitions wellformed

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedSource
