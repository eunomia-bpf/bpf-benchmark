import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge2

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge

/-- Retain the imported linker's exact state after source rows 96 through 127. -/
noncomputable def state3 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.mergeInto state2 ((rows.drop 96).take 32)))

theorem state3_source : CC.Link.mergeInto state2 ((rows.drop 96).take 32) = some state3 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge
