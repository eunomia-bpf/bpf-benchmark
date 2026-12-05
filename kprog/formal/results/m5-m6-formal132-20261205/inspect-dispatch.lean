import KProgFormal.ClightRefinement.Arm64MemcpyReadSelect
open KProgFormal.ClightRefinement
def inspectWalk : Nat → Lean.Expr → String → Lean.Elab.Tactic.TacticM Unit
| 0, e, label => do
    let t ← Lean.Meta.withTransparency .all (Lean.Meta.whnf e)
    Lean.logInfo m!"{label}: {t.getAppFn}"
| depth+1, e, label => do
    let t ← Lean.Meta.withTransparency .all (Lean.Meta.whnf e)
    if t.isAppOfArity ``CC.Stmt.Ssequence 2 then
      Lean.logInfo m!"{label}: sequence"
      inspectWalk depth t.getAppArgs[0]! (label ++ ".0")
      inspectWalk depth t.getAppArgs[1]! (label ++ ".1")
    else if t.isAppOfArity ``CC.Stmt.Sifthenelse 3 then
      Lean.logInfo m!"{label}: if {← Lean.Meta.ppExpr t.getAppArgs[0]!}"
      inspectWalk depth t.getAppArgs[1]! (label ++ ".yes")
      inspectWalk depth t.getAppArgs[2]! (label ++ ".no")
    else if t.isAppOfArity ``CC.Stmt.Sloop 2 then
      Lean.logInfo m!"{label}: loop"
      inspectWalk depth t.getAppArgs[0]! (label ++ ".body")
      inspectWalk depth t.getAppArgs[1]! (label ++ ".cont")
    else
      Lean.logInfo m!"{label}: {(toString (← Lean.Meta.ppExpr t)).take 600}"
example : True := by
  run_tac do
    inspectWalk 9 (← Lean.Elab.Term.elabTerm (← `(Arm64MemcpyReadSelect.afterSelect)) none) "stack"
  exact True.intro
