import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge4

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge

/-- Retain the imported linker's exact state after source rows 160 through 182. -/
noncomputable def state5 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.mergeInto state4 ((rows.drop 160).take 32)))

theorem state5_source : CC.Link.mergeInto state4 ((rows.drop 160).take 32) = some state5 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge
