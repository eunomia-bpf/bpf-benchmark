import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge3

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge

/-- Retain the imported linker's exact state after source rows 128 through 159. -/
noncomputable def state4 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.mergeInto state3 ((rows.drop 128).take 32)))

theorem state4_source : CC.Link.mergeInto state3 ((rows.drop 128).take 32) = some state4 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge
