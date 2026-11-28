import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderSource
import KProgFormal.ClightRefinement.Arm64CiliumCallerHeaderTailValues

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderTailSymbols
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerHeaderTailValues (globalName globalBlock)

/-- Check the exact addresses used by the original tail value schema against
actual linked symbol lookup before reusing those memory-only values. -/
theorem symbols : ∀ i : Fin 2,
    CC.Genv.findSymbol ge.genv_genv (globalName i) = some (globalBlock i) := by
  decide +kernel

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderTailSymbols
