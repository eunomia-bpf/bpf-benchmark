import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddOperands
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpComponent

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddResult
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpComponent
open Arm64CiliumCallerConfigLdpAddCalls (aluLoop tests)

theorem alu_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (x : BitVec 64)
    (op : le.get ___a64_alu_op = some (.Vint 0))
    (lhs : le.get ___a64_alu_lhs = some (.Vlong x))
    (rhs : le.get ___a64_alu_rhs = some (.Vlong 14)) :
    ∃ n, InternalRun ge n (.State procedure aluLoop k e le m)
      (.State procedure .Sskip k e
        (((le.set ___kprog_alu64_res (.Vlong 0)).set ___kprog_alu64_res (.Vlong (x+14))).set ___a64_alu_result (.Vlong (x+14))) m) := by
  have src : aluLoop = aluLoop := rfl
  ldp_walk [aluLoop] [] [op,lhs,rhs]

private structure Parts where
  ptrCall : CC.Stmt
  writeCall : CC.Stmt

open Lean Meta in
private partial def findPointerPath (term : Expr) : MetaM (Option (Array Expr)) := do
  let node ← withTransparency .all (whnf term)
  if node.isAppOfArity ``CC.Stmt.Ssequence 2 then
    let first ← withTransparency .all (whnf node.getAppArgs[0]!)
    if first.isAppOfArity ``CC.Stmt.Scall 3 && first.getAppArgs[0]!.isAppOfArity ``Option.some 2 &&
        first.getAppArgs[0]!.getAppArgs[1]!.isConstOf ``Arm64CiliumCallerUnit._t'1285 then
      return some #[first,node.getAppArgs[1]!]
    match ← findPointerPath node.getAppArgs[0]! with
    | some r => pure (some r)
    | none => findPointerPath node.getAppArgs[1]!
  else if node.isAppOfArity ``CC.Stmt.Sifthenelse 3 then
    match ← findPointerPath node.getAppArgs[1]! with
    | some r => pure (some r)
    | none => findPointerPath node.getAppArgs[2]!
  else pure none

private noncomputable def parts : Parts := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(tests)) none
    let some found ← findPointerPath original | throwError "actual label24 pointer path absent"
    Lean.Elab.Tactic.closeMainGoal `actual_add_pointer_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[found[0]!,found[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_add_pointer_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def ptrCall : CC.Stmt := by run_tac cache (← `(parts.ptrCall))
noncomputable def writeCall : CC.Stmt := by run_tac cache (← `(parts.writeCall))

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddResult
