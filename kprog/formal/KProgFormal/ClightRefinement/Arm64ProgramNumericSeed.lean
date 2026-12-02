import KProgFormal.ClightRefinement.Arm64ProgramFixtureLink
import KProgFormal.Clight.Arm64Numeric

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64ProgramNumericMerge
noncomputable def seed : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.DefAcc.ofList Arm64ProgramFixtureLink.definitions))

theorem seed_source : CC.Link.DefAcc.ofList Arm64ProgramFixtureLink.definitions = seed := by
  run_tac ClightLinkChunks.equality
end KProgFormal.ClightRefinement.Arm64ProgramNumericMerge
