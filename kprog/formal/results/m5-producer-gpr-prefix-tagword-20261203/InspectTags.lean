import KProgFormal.ClightRefinement.X86ProducerGprStore

namespace KProgFormal.ClightRefinement.X86ProducerGprSites

structure Site where
  whole : CC.Stmt
  condition : CC.Expr
  zero : CC.Stmt
  call : CC.Stmt
  saved : CC.Stmt
  destination : CC.Stmt
  tag : CC.Stmt
  following : CC.Stmt
  resultName : CC.Ident
  savedName : CC.Ident

private def sites : List Site := by
  run_tac do
    let mut body ← Lean.Elab.Term.elabTerm (← `(X86ProducerGhostSource.beforeProvider)) none
    let mut rows : Array Lean.Expr := #[]
    for _ in [:16] do
      body ← Lean.Meta.withTransparency .all (Lean.Meta.whnf body)
      unless body.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "original GPR initializer sequence changed"
      let setup ← Lean.Meta.withTransparency .all (Lean.Meta.whnf body.getAppArgs[0]!)
      let tail ← Lean.Meta.withTransparency .all (Lean.Meta.whnf body.getAppArgs[1]!)
      unless setup.isAppOfArity ``CC.Stmt.Ssequence 2 && tail.isAppOfArity ``CC.Stmt.Ssequence 2 do
        throwError "original GPR value/tag pair changed"
      let branch ← Lean.Meta.withTransparency .all (Lean.Meta.whnf setup.getAppArgs[0]!)
      unless branch.isAppOfArity ``CC.Stmt.Sifthenelse 3 do throwError "original GPR source decision changed"
      let route ← Lean.Meta.withTransparency .all (Lean.Meta.whnf branch.getAppArgs[2]!)
      unless route.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "original GPR provider route changed"
      let call ← Lean.Meta.withTransparency .all (Lean.Meta.whnf route.getAppArgs[0]!)
      let saved ← Lean.Meta.withTransparency .all (Lean.Meta.whnf route.getAppArgs[1]!)
      unless call.isAppOfArity ``CC.Stmt.Scall 3 && saved.isAppOfArity ``CC.Stmt.Sset 2 do
        throwError "original GPR provider return changed"
      let result ← Lean.Meta.withTransparency .all (Lean.Meta.whnf call.getAppArgs[0]!)
      unless result.isAppOfArity ``Option.some 2 do throwError "original GPR provider result missing"
      rows := rows.push (← Lean.Meta.mkAppM ``Site.mk #[body,branch.getAppArgs[0]!,branch.getAppArgs[1]!,
        route.getAppArgs[0]!,route.getAppArgs[1]!,setup.getAppArgs[1]!,tail.getAppArgs[0]!,tail.getAppArgs[1]!,
        result.getAppArgs[1]!,saved.getAppArgs[0]!])
      body := tail.getAppArgs[1]!
    Lean.Elab.Tactic.closeMainGoal `original_x86_gpr_sites
      (← Lean.Meta.mkListLit (Lean.mkConst ``Site) rows.toList)

def site (i : Fin 16) : Site := sites[i.val]'(by have size : sites.length = 16 := rfl; rw [size]; exact i.isLt)
def valueRow (i : Fin 16) : Fin 32 := ⟨2 * i.val, by omega⟩
def tagRow (i : Fin 16) : Fin 32 := ⟨2 * i.val + 1, by omega⟩


#reduce (site 0).tag
#reduce (site 4).tag
end KProgFormal.ClightRefinement.X86ProducerGprSites
