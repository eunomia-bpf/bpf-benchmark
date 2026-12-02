import KProgFormal.ClightRefinement.Arm64ProducerLinkMerge0

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64ProducerLinkMerge
/-- Merge the original entry-unit rows into the original complete simulator index. -/
noncomputable def state1 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.mergeInto state0
    ((Arm64Entry.global_definitions.drop 32).take 32)))

theorem state1_source : CC.Link.mergeInto state0
    ((Arm64Entry.global_definitions.drop 32).take 32) = some state1 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64ProducerLinkMerge
