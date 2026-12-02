import KProgFormal.ClightRefinement.Arm64ProducerInitial3

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64ProducerLinkMerge
/-- Exact initial index after the next original simulator source slice. -/
noncomputable def initial4 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(ClightLinkChunks.initialInto initial3
    ((Arm64Program.global_definitions.drop 128).take 32)))

theorem initial4_source : ClightLinkChunks.initialInto initial3
    ((Arm64Program.global_definitions.drop 128).take 32) = initial4 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64ProducerLinkMerge
