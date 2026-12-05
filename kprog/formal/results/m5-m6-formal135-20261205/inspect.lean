import KProgFormal.ClightRefinement.Arm64MemsetTagTransfer
open Lean Meta Elab Command
set_option maxRecDepth 4000
partial def shape (e : Expr) (depth : Nat) : MetaM Unit := do
  if depth > 8 then return
  let a ← withTransparency .all (whnf e)
  if depth >= 5 then logInfo m!"node: {a}"
  logInfo m!"{String.ofList (List.replicate depth ' ')}{a.getAppFn.constName!}"
  if a.isAppOfArity ``CC.Stmt.Ssequence 2 || a.isAppOfArity ``CC.Stmt.Sloop 2 then
    for x in a.getAppArgs do shape x (depth + 1)
  if a.isAppOfArity ``CC.Stmt.Sifthenelse 3 then
    shape a.getAppArgs[1]! (depth + 1)
    shape a.getAppArgs[2]! (depth + 1)
run_elab do
  shape (← Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64MemsetTagTransfer.loop)) none) 0
