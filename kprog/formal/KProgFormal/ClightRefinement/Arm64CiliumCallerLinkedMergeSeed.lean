import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedNames
import KProgFormal.ClightRefinement.ClightInitialChunks

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge

noncomputable def right : CC.Program := CC.Link.renameProgram
  Arm64CiliumCallerLinkedProgram.privateNames Arm64Program.prog
noncomputable def rows : List (CC.Ident × CC.GlobDef CC.FunDef CC.Ty) := right.prog_defs

/-- The actual caller's complete initial symbol index. -/
noncomputable def seed : CC.Link.DefAcc := by
  run_tac ClightLinkChunks.cache (← `(CC.Link.DefAcc.ofList Arm64CiliumCallerUnit.prog.prog_defs))

theorem seed_source : CC.Link.DefAcc.ofList Arm64CiliumCallerUnit.prog.prog_defs = seed := by
  run_tac ClightLinkChunks.equality

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMerge
