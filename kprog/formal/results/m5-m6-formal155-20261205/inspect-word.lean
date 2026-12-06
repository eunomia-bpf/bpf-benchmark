import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPSecondOffsetNumeric
open Lean Meta Elab Command Term
run_elab do
  let t ← Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPSecondOffsetNumeric.after)) none
  let rec walk (t : Expr) (depth : Nat) (path : String) : TermElabM Unit := do
    let a ← withTransparency .all (whnf t)
    if t.isConst then logInfo m!"{path} constant {t.constName!}"
    if a.isAppOfArity ``CC.Stmt.Sset 2 then logInfo m!"{path} set {a.getAppArgs[0]!}"
    if depth > 0 then
      for i in [:a.getAppArgs.size] do
        let arg := a.getAppArgs[i]!
        let ty ← inferType arg
        if ty.isConstOf ``CC.Stmt then walk arg (depth - 1) (path ++ "." ++ toString i)
  let outer ← withTransparency .all (whnf t)
  let group ← withTransparency .all (whnf outer.getAppArgs[0]!)
  let pair ← withTransparency .all (whnf group.getAppArgs[0]!)
  let word ← withTransparency .all (whnf pair.getAppArgs[0]!)
  walk word.getAppArgs[0]! 10 "word"
