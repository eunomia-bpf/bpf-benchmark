import KProgFormal.ClightRefinement.Arm64PointerWriteFrame
import KProgFormal.ClightRefinement.Arm64ProgramEntryLinkedBindings

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64PointerWrite.Linked

open Arm64Producer (HeaderLocal)
open Arm64ProducerRegisterStorage Arm64ProgramEntryLinked

/-- Check the actual merged composites, including the union's pointer field. -/
theorem layout : GprLayout ge := by
  constructor <;> run_tac sourceEquality

/-- The pointer procedure occupies its real source-linked block, not the
block adjacent to the scalar writer. The original function body is retained. -/
theorem binding :
    CC.Genv.findSymbol ge.genv_genv Arm64Program._kprog_arm64_program_write_pointer =
      some (CC.Positive.ofNat 67) ∧
    CC.Genv.findFunctPtr ge.genv_genv (CC.Positive.ofNat 67) =
      some (.Internal procedure) := by
  constructor <;> run_tac sourceEquality

end KProgFormal.ClightRefinement.Arm64PointerWrite.Linked
