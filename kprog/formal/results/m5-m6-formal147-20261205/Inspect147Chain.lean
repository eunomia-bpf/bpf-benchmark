import KProgFormal.ClightRefinement.Arm64ProgramEntryCmpFlags
open Lean Elab Term Meta
run_elab do
  let source ← withTransparency .all (whnf (← elabTerm (← `(KProgFormal.ClightRefinement.Arm64ProgramEntryCmpBranch.choice)) none))
  let inner ← withTransparency .all (whnf source.getAppArgs[2]!)
  let wide ← withTransparency .all (whnf inner.getAppArgs[1]!)
  let mut current := wide
  for i in [:20] do
    let node ← withTransparency .all (whnf current)
    unless node.isAppOfArity ``CC.Stmt.Sifthenelse 3 do
      logInfo m!"stop {i}: {node.getAppFn}"
      break
    let condition ← withTransparency .all (whnf node.getAppArgs[0]!)
    logInfo m!"condition {i}: {condition}"
    current := node.getAppArgs[2]!
