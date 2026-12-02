import KProgFormal.ClightRefinement.Arm64ProgramNumericSeed

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64ProgramNumericMerge
/-- The original Numeric support declarations merge into the reached index. -/
noncomputable def state0 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.mergeInto seed
    ((Arm64Numeric.global_definitions.drop 0).take 32)))

theorem state0_source : CC.Link.mergeInto seed
    ((Arm64Numeric.global_definitions.drop 0).take 32) = some state0 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64ProgramNumericMerge
