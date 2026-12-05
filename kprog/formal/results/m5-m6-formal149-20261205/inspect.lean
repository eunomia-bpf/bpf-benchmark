import KProgFormal.ClightRefinement.Arm64CiliumCallerXDPReadRoute
open Lean Meta Elab Command Term
run_elab do
  let t ← Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerXDPReadRoute.selected)) none
  let rec walk (t : Expr) (depth : Nat) (path : String) : TermElabM Unit := do
    let a ← withTransparency .all (whnf t)
    logInfo m!"{path}: {a.getAppFn.constName!}"
    if a.isAppOfArity ``CC.Stmt.Sset 2 then logInfo m!"  setter: {a.getAppArgs[0]!}"
    if a.isAppOfArity ``CC.Stmt.Sifthenelse 3 then logInfo m!"  condition: {a.getAppArgs[0]!}"
    if depth > 0 then
      for i in [:a.getAppArgs.size] do
        let arg := a.getAppArgs[i]!
        let ty ← inferType arg
        if ty.isConstOf ``CC.Stmt then walk arg (depth - 1) (path ++ "." ++ toString i)
  walk t 7 "root"
