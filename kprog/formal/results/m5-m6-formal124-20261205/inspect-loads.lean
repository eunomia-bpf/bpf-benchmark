import KProgFormal.ClightRefinement.Arm64MemsetStart
set_option Elab.async false
open KProgFormal.ClightRefinement
example : True := by
  run_tac do
    let root ← Lean.Elab.Term.elabTerm (← `(Arm64MemsetSource.handler.fn_body)) none
    let mut pending : Array Lean.Expr := #[root]
    let mut count := 0
    while !pending.isEmpty do
      let term := pending.back!
      pending := pending.pop
      let actual ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      let args := actual.getAppArgs
      if actual.isAppOfArity ``CC.Stmt.Sbuiltin 4 then
        if args[1]!.isAppOfArity ``CC.ExtFun.EF_vload 1 then
          Lean.logInfo m!"load result: {← Lean.Meta.ppExpr args[0]!}; arguments: {← Lean.Meta.ppExpr args[3]!}"
      else if actual.isAppOfArity ``CC.Stmt.Ssequence 2 then
        let first ← Lean.Meta.withTransparency .all (Lean.Meta.whnf args[0]!)
        let last ← Lean.Meta.withTransparency .all (Lean.Meta.whnf args[1]!)
        if first.isAppOfArity ``CC.Stmt.Sset 2 && last.isAppOfArity ``CC.Stmt.Sbuiltin 4 then
          if count < 0 then Lean.logInfo m!"header: {← Lean.Meta.ppExpr first}; builtin: {← Lean.Meta.ppExpr last.getAppArgs[1]!}"
          count := count + 1
        pending := pending.push args[1]! |>.push args[0]!
      else if actual.isAppOfArity ``CC.Stmt.Sloop 2 then
        pending := pending.push args[1]! |>.push args[0]!
      else if actual.isAppOfArity ``CC.Stmt.Sifthenelse 3 then
        pending := pending.push args[2]! |>.push args[1]!
      else if actual.isAppOfArity ``CC.Stmt.Sswitch 2 then pending := pending.push args[1]!
      else if actual.isAppOfArity ``CC.LStmts.LScons 3 then
        pending := pending.push args[2]! |>.push args[1]!
    Lean.logInfo m!"matches: {count}"
  trivial
