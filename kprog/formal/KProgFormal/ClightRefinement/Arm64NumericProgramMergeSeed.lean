import KProgFormal.ClightRefinement.Arm64RegisterWriteFrame
import KProgFormal.Clight.Arm64Numeric
import KProgFormal.ClightRefinement.ClightInitialChunks

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64NumericProgramMerge

noncomputable def rows := Arm64Numeric.prog.prog_defs
noncomputable def seed : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.DefAcc.ofList Arm64Producer.Binding.program.prog_defs))
theorem seed_source : CC.Link.DefAcc.ofList Arm64Producer.Binding.program.prog_defs = seed := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64NumericProgramMerge
