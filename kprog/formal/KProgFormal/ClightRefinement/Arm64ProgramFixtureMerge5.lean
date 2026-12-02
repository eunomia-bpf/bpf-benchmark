import KProgFormal.ClightRefinement.Arm64ProgramFixtureMerge4

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64ProgramFixtureMerge
/-- The exact imported linker state after the next complete source slice. -/
noncomputable def state5 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.mergeInto state4
    ((Arm64Program.global_definitions.drop 160).take 32)))

theorem state5_source : CC.Link.mergeInto state4
    ((Arm64Program.global_definitions.drop 160).take 32) = some state5 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64ProgramFixtureMerge
