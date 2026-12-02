import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMergeSeed

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge

/-- Retain the imported linker's exact state after source rows 0 through 31. -/
noncomputable def state0 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.mergeInto seed ((rows.drop 0).take 32)))

theorem state0_source : CC.Link.mergeInto seed ((rows.drop 0).take 32) = some state0 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge
