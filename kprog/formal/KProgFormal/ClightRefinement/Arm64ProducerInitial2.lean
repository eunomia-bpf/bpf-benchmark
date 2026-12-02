import KProgFormal.ClightRefinement.Arm64ProducerInitial1

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64ProducerLinkMerge
/-- Exact initial index after the next original simulator source slice. -/
noncomputable def initial2 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(ClightLinkChunks.initialInto initial1
    ((Arm64Program.global_definitions.drop 64).take 32)))

theorem initial2_source : ClightLinkChunks.initialInto initial1
    ((Arm64Program.global_definitions.drop 64).take 32) = initial2 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64ProducerLinkMerge
