import CCLib.Linking
import Lean

namespace KProgFormal.ClightRefinement.ClightLinkChunks

/-- Compose the imported linker's exact accumulator across source slices. -/
theorem merge_append (a : CC.Link.DefAcc) (xs ys : List (CC.Ident × CC.GlobDef CC.FunDef CC.Ty)) :
    CC.Link.mergeInto a (xs ++ ys) =
      (CC.Link.mergeInto a xs).bind (fun reached => CC.Link.mergeInto reached ys) := by
  induction xs generalizing a with
  | nil => rfl
  | cons row rest ih =>
    simp only [List.cons_append,CC.Link.mergeInto]
    cases inserted : CC.Link.insertDef a row with
    | none => rfl
    | some next => exact ih next

/-- Expose only the index constructors; source function bodies remain references. -/
private partial def tree (value : Lean.Expr) : Lean.MetaM Lean.Expr := do
  let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf value)
  if node.isAppOfArity ``CC.PTree.Node 4 then
    let args := node.getAppArgs
    let left ← tree args[1]!
    let slot ← Lean.Meta.withTransparency .all (Lean.Meta.whnf args[2]!)
    let slot ← if slot.isAppOfArity ``Option.some 2 then do
      let body ← Lean.Meta.withTransparency .all (Lean.Meta.whnf slot.getAppArgs[1]!)
      pure (Lean.mkAppN slot.getAppFn #[slot.getAppArgs[0]!,body])
      else pure slot
    let right ← tree args[3]!
    pure (Lean.mkAppN node.getAppFn #[args[0]!,left,slot,right])
  else if node.isAppOfArity ``CC.PTree.Leaf 1 then pure node
  else throwError "expected original linker trie"

/-- Cache one imported-linker state, with definitional equality kernel checked. -/
def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let original ← Lean.Elab.Term.elabTerm source none
  let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
  let node ← if node.isAppOfArity ``Option.some 2 then pure node.getAppArgs[1]! else pure node
  let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf node)
  unless node.isAppOfArity ``CC.Link.DefAcc.mk 2 do throwError "expected successful original merge"
  let args := node.getAppArgs
  let order ← Lean.Meta.withTransparency .all (Lean.Meta.reduce args[0]!)
  let definitions ← tree args[1]!
  Lean.Elab.Tactic.closeMainGoal `actual_linker_state (Lean.mkAppN node.getAppFn #[order,definitions])

/-- Closed equality evidence is assigned directly for the kernel to check. -/
def equality : Lean.Elab.Tactic.TacticM Unit := do
  let goal ← Lean.Elab.Tactic.getMainGoal
  let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
  unless target.isAppOfArity ``Eq 3 do throwError "expected source equality"
  goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
  Lean.Elab.Tactic.replaceMainGoal []

end KProgFormal.ClightRefinement.ClightLinkChunks
