import KProgFormal.ClightRefinement.X86ProducerPushMetadataSource
set_option Elab.async false
open KProgFormal.ClightRefinement
example : True := by
  run_tac do
    let mut pending := #[← Lean.Elab.Term.elabTerm (← `(X86ProducerPushMetadataSource.clear 5)) none]
    for _ in [:200] do
      if pending.isEmpty then break
      let term := pending.back!
      pending := pending.pop
      let t ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      if t.isAppOfArity ``CC.Stmt.Ssequence 2 then
        pending := (pending.push t.getAppArgs[1]!).push t.getAppArgs[0]!
      else if t.isAppOfArity ``CC.Stmt.Sloop 2 then
        pending := pending.push t.getAppArgs[0]!
      else if t.isConstOf ``CC.Stmt.Sbreak then pure ()
      else Lean.logInfo m!"PRIMITIVE {t}"
  trivial
