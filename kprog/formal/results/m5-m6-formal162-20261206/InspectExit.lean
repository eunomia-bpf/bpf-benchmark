import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigBytePrefix
open KProgFormal.ClightRefinement
example : True := by
  run_tac do
    let tree := fun (e : Lean.Expr) (path : String) => do
      let n ← Lean.Meta.withTransparency .all (Lean.Meta.whnf e)
      Lean.logInfo m!"{path}: {n.getAppFn.constName}"
      pure n.getAppArgs
    let term ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigBytePrefix.checkContinuation CC.Cont.Kstop)) none
    let a ← tree term "root"
    let b ← tree a[1]! "next"
    let c ← tree b[2]! "tail"
    let mut statement := c[0]!
    for i in [:6] do
      let n ← Lean.Meta.withTransparency .all (Lean.Meta.whnf statement)
      if n.isAppOfArity ``CC.Stmt.Ssequence 2 then
        let head ← Lean.Meta.withTransparency .all (Lean.Meta.whnf n.getAppArgs[0]!)
        Lean.logInfo m!"node {i}: {head.getAppFn.constName}"
        if head.isAppOfArity ``CC.Stmt.Sset 2 then
          Lean.logInfo m!"set {head.getAppArgs[0]!} := {head.getAppArgs[1]!}"
        if head.isAppOfArity ``CC.Stmt.Sifthenelse 3 then
          Lean.logInfo m!"guard: {head.getAppArgs[0]!}"
        statement := n.getAppArgs[1]!
      else
        Lean.logInfo m!"tail {i}: {n.getAppFn.constName}"
    pure ()
  trivial
