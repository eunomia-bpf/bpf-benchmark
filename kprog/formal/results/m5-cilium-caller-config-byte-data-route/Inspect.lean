import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteFaultExit
set_option Elab.async false
open Lean Elab Meta
run_cmd Elab.Command.liftTermElabM do
  let original ← Elab.Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteFaultExit.data)) none
  let rec shape (term : Expr) (path : String) (depth : Nat) : MetaM Unit := do
    let node ← withTransparency .all (whnf term)
    let ctor := node.getAppFn.constName!
    logInfo m!"{path}: {ctor}"
    if depth > 0 then
      let args := node.getAppArgs
      if ctor == ``CC.Stmt.Ssequence || ctor == ``CC.Stmt.Sloop then
        shape args[0]! (path ++ ".0") (depth-1)
        shape args[1]! (path ++ ".1") (depth-1)
      else if ctor == ``CC.Stmt.Sset then
        logInfo m!"{path} sets {← ppExpr args[0]!}"
  shape original "data" 5
