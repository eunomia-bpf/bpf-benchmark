import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge1

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge

/-- Retain the imported linker's exact state after source rows 64 through 95. -/
noncomputable def state2 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.mergeInto state1 ((rows.drop 64).take 32)))

theorem state2_source : CC.Link.mergeInto state1 ((rows.drop 64).take 32) = some state2 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge
