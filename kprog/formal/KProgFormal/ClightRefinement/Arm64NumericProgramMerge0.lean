import KProgFormal.ClightRefinement.Arm64NumericProgramMergeSeed

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64NumericProgramMerge

noncomputable def state0 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.mergeInto seed ((rows.drop 0).take 32)))
theorem state0_source : CC.Link.mergeInto seed ((rows.drop 0).take 32) = some state0 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64NumericProgramMerge
