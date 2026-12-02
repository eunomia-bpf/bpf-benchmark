import KProgFormal.ClightRefinement.Arm64ProducerInitial0

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64ProducerLinkMerge
/-- Exact initial index after the next original simulator source slice. -/
noncomputable def initial1 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(ClightLinkChunks.initialInto initial0
    ((Arm64Program.global_definitions.drop 32).take 32)))

theorem initial1_source : ClightLinkChunks.initialInto initial0
    ((Arm64Program.global_definitions.drop 32).take 32) = initial1 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64ProducerLinkMerge
