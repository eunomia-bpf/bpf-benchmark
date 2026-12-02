import KProgFormal.ClightRefinement.Arm64ProgramFixtureMerge3

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64ProgramFixtureMerge
/-- The exact imported linker state after the next complete source slice. -/
noncomputable def state4 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.mergeInto state3
    ((Arm64Program.global_definitions.drop 128).take 32)))

theorem state4_source : CC.Link.mergeInto state3
    ((Arm64Program.global_definitions.drop 128).take 32) = some state4 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64ProgramFixtureMerge
