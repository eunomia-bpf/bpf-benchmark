import KProgFormal.ClightRefinement.Arm64ProgramEntryCmpFlags
open Lean Elab Term Meta
run_elab do
  let source ← withTransparency .all (whnf (← elabTerm (← `(KProgFormal.ClightRefinement.Arm64ProgramEntryCmpBranch.choice)) none))
  let inner ← withTransparency .all (whnf source.getAppArgs[2]!)
  let wide ← withTransparency .all (whnf inner.getAppArgs[1]!)
  logInfo m!"wide source: {wide}"
