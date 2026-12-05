import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWord20
open Lean Meta Elab Command Term
run_elab do
  let t ← Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWord20.afterWord)) none
  let rec walk (t : Expr) (depth : Nat) (path : String) : TermElabM Unit := do
    logInfo m!"{path}: raw {t.getAppFn.constName!}"
    let a ← withTransparency .all (whnf t)
    logInfo m!"{path}: {a.getAppFn.constName!}"
    if a.isAppOfArity ``CC.Stmt.Slabel 2 then logInfo m!"  label {a.getAppArgs[0]!}"
    if a.isAppOfArity ``CC.Stmt.Sset 2 then logInfo m!"  assignment {a}"
    if a.isAppOfArity ``CC.Stmt.Scall 3 then logInfo m!"  call-result {a.getAppArgs[0]!}"
    if depth > 0 then
      for i in [:a.getAppArgs.size] do
        let arg := a.getAppArgs[i]!
        let ty ← inferType arg
        if ty.isConstOf ``CC.Stmt then walk arg (depth - 1) (path ++ "." ++ toString i)
  let mut selected := t
  for i in [0,0,1,0,2,1] do
    let a ← withTransparency .all (whnf selected)
    selected := a.getAppArgs[i]!
  walk selected 6 "selected"
