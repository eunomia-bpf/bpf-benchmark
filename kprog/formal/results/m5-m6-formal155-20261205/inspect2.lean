import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterSuffix20
open Lean Meta Elab Command Term
run_elab do
  let t ← Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPAlignment.after)) none
  let rec walk (t : Expr) (depth : Nat) (path : String) : TermElabM Unit := do
    let a ← withTransparency .all (whnf t)
    logInfo m!"{path}: {a.getAppFn.constName!} [{if t.isConst then t.constName!.toString else "expression"}]"
    if a.isAppOfArity ``CC.Stmt.Sifthenelse 3 then logInfo m!"{path} condition: {a.getAppArgs[0]!}"
    if a.isAppOfArity ``CC.Stmt.Sset 2 then logInfo m!"{path} assignment: {a}"
    if depth > 0 then
      for i in [:a.getAppArgs.size] do
        let arg := a.getAppArgs[i]!
        let ty ← inferType arg
        if ty.isConstOf ``CC.Stmt then walk arg (depth - 1) (path ++ "." ++ toString i)
  let outer ← withTransparency .all (whnf t)
  let choose ← withTransparency .all (whnf outer.getAppArgs[0]!)
  let stores ← withTransparency .all (whnf choose.getAppArgs[2]!)
  logInfo m!"first store {stores.getAppArgs[0]!}"
  let second ← withTransparency .all (whnf stores.getAppArgs[1]!)
  let loop ← withTransparency .all (whnf second.getAppArgs[1]!)
  logInfo m!"second loop {loop.getAppArgs[0]!}, {loop.getAppArgs[1]!}"
  walk loop.getAppArgs[0]! 4 "second"
