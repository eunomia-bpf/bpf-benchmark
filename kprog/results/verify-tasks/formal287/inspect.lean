import KProgFormal.ClightRefinement.X86CallFrameEntry
open KProgFormal.ClightRefinement
run_elab do
  let rec shape (e : Lean.Expr) (depth : Nat) : Lean.MetaM String := do
    let e ← Lean.Meta.withTransparency .all (Lean.Meta.whnf e)
    let name := e.getAppFn.constName!.toString.splitOn "." |>.getLast!
    if depth == 0 then return name
    let args := e.getAppArgs
    if name == "Ssequence" || name == "Sloop" then
      return name ++ "(" ++ (← shape args[0]! (depth-1)) ++ "," ++ (← shape args[1]! (depth-1)) ++ ")"
    if name == "Sifthenelse" then
      return name ++ "(" ++ (← shape args[1]! (depth-1)) ++ "," ++ (← shape args[2]! (depth-1)) ++ ")"
    return name
  let e ← Lean.Elab.Term.elabTerm (← `(X86CallFrameEntry.afterSp)) none
  Lean.logInfo (← shape e 8)
