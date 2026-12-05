import KProgFormal.ClightRefinement.Arm64MemsetStart
open KProgFormal.ClightRefinement
example : True := by
  run_tac do
    for n in [6,7,8,9] do
      let name := Lean.Name.str `KProgFormal.ClightGenerated.Arm64Program ("s_kprog_arm64_program_memset_" ++ toString n)
      let term ← Lean.Elab.Term.elabTerm (Lean.mkIdent name) none
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      Lean.logInfo m!"chunk {n}: {node.getAppFn}"
  trivial
