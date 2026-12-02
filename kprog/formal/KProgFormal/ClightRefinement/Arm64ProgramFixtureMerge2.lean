import KProgFormal.ClightRefinement.Arm64ProgramFixtureMerge1

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64ProgramFixtureMerge
/-- The exact imported linker state after the next complete source slice. -/
noncomputable def state2 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.mergeInto state1
    ((Arm64Program.global_definitions.drop 64).take 32)))

theorem state2_source : CC.Link.mergeInto state1
    ((Arm64Program.global_definitions.drop 64).take 32) = some state2 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64ProgramFixtureMerge
