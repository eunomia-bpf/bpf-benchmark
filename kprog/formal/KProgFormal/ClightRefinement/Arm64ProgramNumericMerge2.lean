import KProgFormal.ClightRefinement.Arm64ProgramNumericMerge1

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64ProgramNumericMerge
/-- The original Numeric support declarations merge into the reached index. -/
noncomputable def state2 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.mergeInto state1
    ((Arm64Numeric.global_definitions.drop 64).take 32)))

theorem state2_source : CC.Link.mergeInto state1
    ((Arm64Numeric.global_definitions.drop 64).take 32) = some state2 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64ProgramNumericMerge
