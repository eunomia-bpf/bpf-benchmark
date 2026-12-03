import KProgFormal.ClightRefinement.X86CallFrameStages
open Lean Elab Command Term Meta
partial def inspectStmt (e : Expr) : TermElabM Unit := do
  let e ← withTransparency .all (whnf e)
  let args := e.getAppArgs
  if e.isAppOfArity ``CC.Stmt.Ssequence 2 || e.isAppOfArity ``CC.Stmt.Sloop 2 then
    logInfo m!"{e.getAppFn}"
    for a in args do inspectStmt a
  else logInfo m!"{e}"
run_cmd liftTermElabM do
  inspectStmt (← elabTerm (← `(KProgFormal.ClightRefinement.X86CallFrameStages.clear 0)) none)
