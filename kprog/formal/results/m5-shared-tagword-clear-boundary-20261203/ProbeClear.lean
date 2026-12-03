import KProgFormal.ClightRefinement.X86CallFrameStages
open Lean Elab Command Term Meta
run_cmd do
  liftTermElabM do
    let e ← elabTerm (← `(KProgFormal.ClightRefinement.X86CallFrameStages.clear 0)) none
    let e ← withTransparency .all (reduce e)
    logInfo m!"{e}"
