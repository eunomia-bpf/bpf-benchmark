import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterAddress19
open Lean Meta Elab Command Term
run_elab do
  let t ← Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterAddress19.after)) none
  let rec walk (t : Expr) (depth : Nat) (path : String) : TermElabM Unit := do
    let a ← withTransparency .all (whnf t)
    if t.isConst then logInfo m!"{path} constant {t.constName!}"
    if a.isAppOfArity ``CC.Stmt.Sifthenelse 3 then logInfo m!"{path} condition {a.getAppArgs[0]!}"
    if a.isAppOfArity ``CC.Stmt.Sset 2 then logInfo m!"{path} value {a.getAppArgs[1]!}"
    if a.isAppOfArity ``CC.Stmt.Sset 2 then logInfo m!"{path} set {a.getAppArgs[0]!}"
    if depth > 0 then
      for i in [:a.getAppArgs.size] do
        let arg := a.getAppArgs[i]!
        let ty ← inferType arg
        if ty.isConstOf ``CC.Stmt then walk arg (depth - 1) (path ++ "." ++ toString i)
  walk t 7 "scalar"
