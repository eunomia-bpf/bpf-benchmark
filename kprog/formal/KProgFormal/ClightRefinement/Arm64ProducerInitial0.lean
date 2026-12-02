import KProgFormal.Clight.Arm64Program
import KProgFormal.ClightRefinement.ClightInitialChunks

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64ProducerLinkMerge
/-- Exact initial index after the next original simulator source slice. -/
noncomputable def initial0 : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(ClightLinkChunks.initialInto ClightLinkChunks.empty
    ((Arm64Program.global_definitions.drop 0).take 32)))

theorem initial0_source : ClightLinkChunks.initialInto ClightLinkChunks.empty
    ((Arm64Program.global_definitions.drop 0).take 32) = initial0 := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64ProducerLinkMerge
