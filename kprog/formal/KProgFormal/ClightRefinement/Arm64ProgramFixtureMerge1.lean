import KProgFormal.ClightRefinement.Arm64ProgramFixtureMerge0

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64ProgramFixtureMerge
/-- The exact imported linker state after the next complete source slice. -/
noncomputable def state1 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.mergeInto state0
    ((Arm64Program.global_definitions.drop 32).take 32)))

theorem state1_source : CC.Link.mergeInto state0
    ((Arm64Program.global_definitions.drop 32).take 32) = some state1 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64ProgramFixtureMerge
