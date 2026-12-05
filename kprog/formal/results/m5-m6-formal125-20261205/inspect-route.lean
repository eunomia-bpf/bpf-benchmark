import KProgFormal.ClightRefinement.Arm64MemsetTagRead
open KProgFormal.ClightRefinement
partial def walk (term : Lean.Expr) (depth : Nat) (label : String) : Lean.Elab.Tactic.TacticM Unit := do
  let actual ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
  let name := actual.getAppFn.constName!
  let args := actual.getAppArgs
  Lean.logInfo m!"{label}: {name}"
  if depth > 0 then
    if name == ``CC.Stmt.Ssequence || name == ``CC.Stmt.Sloop then
      walk args[0]! (depth-1) (label++".0")
      walk args[1]! (depth-1) (label++".1")
    else if name == ``CC.Stmt.Sifthenelse then
      Lean.logInfo m!"{label}.condition: {args[0]!}"
      walk args[1]! (depth-1) (label++".yes")
      walk args[2]! (depth-1) (label++".no")
    else if name == ``CC.Stmt.Sset then
      Lean.logInfo m!"{label}.assignment: {actual}"
example : True := by
  run_tac do
    walk (← Lean.Elab.Term.elabTerm (← `(Arm64MemsetTagRead.afterTag)) none) 3 "route"
  trivial
