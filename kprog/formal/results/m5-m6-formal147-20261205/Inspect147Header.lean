import KProgFormal.ClightRefinement.Arm64CiliumCallerContextGPR
open Lean Elab Term Meta
run_elab do
  let mut current ← elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerContextGPR.after)) none
  for _ in [:12] do
    let source ← withTransparency .all (whnf current)
    current := source.getAppArgs[1]!
  let source ← withTransparency .all (whnf current)
  logInfo m!"header continuation: {source}"
