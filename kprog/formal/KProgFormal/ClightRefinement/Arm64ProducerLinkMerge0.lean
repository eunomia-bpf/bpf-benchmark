import KProgFormal.ClightRefinement.Arm64ProducerLinkSeed

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64ProducerLinkMerge
/-- Merge the original entry-unit rows into the original complete simulator index. -/
noncomputable def state0 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.mergeInto seed
    ((Arm64Entry.global_definitions.drop 0).take 32)))

theorem state0_source : CC.Link.mergeInto seed
    ((Arm64Entry.global_definitions.drop 0).take 32) = some state0 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64ProducerLinkMerge
