import KProgFormal.Clight.Arm64ProgramFixture
import KProgFormal.Clight.Arm64Program
import KProgFormal.ClightRefinement.ClightLinkChunks

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64ProgramFixtureMerge
noncomputable def seed : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.DefAcc.ofList Arm64ProgramFixture.global_definitions))

theorem seed_source : CC.Link.DefAcc.ofList Arm64ProgramFixture.global_definitions = seed := by
  run_tac ClightLinkChunks.equality
end KProgFormal.ClightRefinement.Arm64ProgramFixtureMerge
