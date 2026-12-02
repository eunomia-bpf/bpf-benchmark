import KProgFormal.ClightRefinement.Arm64CiliumCallerLink
import KProgFormal.Clight.Arm64Program
import CCLib.Linking

set_option Elab.async false
set_option maxHeartbeats 4000000
set_option maxRecDepth 4096

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedProgram

/-- Cache the original finite private-symbol map before applying it to each row. -/

noncomputable def privateNames : CC.Ident → CC.Ident := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm
      (← `(CC.Link.privateRenaming Arm64CiliumCallerUnit.prog Arm64Program.prog)) none
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    let .lam name ty body info := node | throwError "actual private renaming changed"
    unless body.isAppOfArity ``Option.getD 3 do throwError "actual renaming default changed"
    let args := body.getAppArgs
    let getter := args[1]!
    unless getter.isAppOfArity ``CC.PTree.get 3 do throwError "actual renaming lookup changed"
    let tree ← Lean.Meta.withTransparency .all (Lean.Meta.reduce getter.getAppArgs[2]!)
    let lookup := Lean.mkAppN getter.getAppFn #[getter.getAppArgs[0]!,getter.getAppArgs[1]!,tree]
    Lean.Elab.Tactic.closeMainGoal `actual_private_renaming
      (.lam name ty (Lean.mkAppN body.getAppFn #[args[0]!,lookup,args[2]!]) info)


theorem renaming_source :
    CC.Link.privateRenaming Arm64CiliumCallerUnit.prog Arm64Program.prog = privateNames := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    goal.assign (← Lean.Meta.mkEqRefl (Lean.mkConst ``privateNames))
    Lean.Elab.Tactic.replaceMainGoal []


end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedProgram
