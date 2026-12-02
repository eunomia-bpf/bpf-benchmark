import KProgFormal.ClightRefinement.Arm64ProducerInitial5
import KProgFormal.Clight.Arm64Entry

set_option Elab.async false
set_option maxRecDepth 4096

namespace KProgFormal.ClightRefinement.Arm64ProducerLinkMerge
noncomputable def seed : CC.Link.DefAcc := initial5

theorem seed_source : CC.Link.DefAcc.ofList Arm64Program.global_definitions = seed := by
  have finish : ClightLinkChunks.initialInto initial5 (Arm64Program.global_definitions.drop 192) = initial5 := rfl
  have part5 := ClightLinkChunks.initial_slice Arm64Program.global_definitions 160 32
    initial4 initial5 initial5 initial5_source finish
  have part4 := ClightLinkChunks.initial_slice Arm64Program.global_definitions 128 32
    initial3 initial4 initial5 initial4_source part5
  have part3 := ClightLinkChunks.initial_slice Arm64Program.global_definitions 96 32
    initial2 initial3 initial5 initial3_source part4
  have part2 := ClightLinkChunks.initial_slice Arm64Program.global_definitions 64 32
    initial1 initial2 initial5 initial2_source part3
  have part1 := ClightLinkChunks.initial_slice Arm64Program.global_definitions 32 32
    initial0 initial1 initial5 initial1_source part2
  have part0 := ClightLinkChunks.initial_slice Arm64Program.global_definitions 0 32
    ClightLinkChunks.empty initial0 initial5 initial0_source part1
  exact (ClightLinkChunks.initial_source _).trans part0
end KProgFormal.ClightRefinement.Arm64ProducerLinkMerge
