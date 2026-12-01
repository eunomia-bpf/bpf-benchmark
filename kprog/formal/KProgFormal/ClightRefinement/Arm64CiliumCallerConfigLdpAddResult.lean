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

syntax (name := walkTo) "walk_to" "[" Lean.Parser.Tactic.simpLemma,* "]" "[" Lean.Parser.Tactic.simpLemma,* "]" : tactic
open Lean Elab Tactic in
elab_rules : tactic
  | `(tactic| walk_to [$defs,*] [$facts,*]) => do
  evalTactic (← `(tactic| repeat apply Exists.intro))
  let mut done := false
  for _ in [:1500] do
    if !done then
      let goal ← getMainGoal
      let runType ← Meta.withTransparency .reducible (Meta.whnf (← goal.getType))
      unless runType.isAppOfArity ``InternalRun 4 do throwError "walk_to goal changed"
      let state ← Meta.withTransparency .all (Meta.whnf runType.getAppArgs[2]!)
      let endpoint ← Meta.withTransparency .all (Meta.whnf runType.getAppArgs[3]!)
      let sameStatement ← Meta.withNewMCtxDepth (Meta.isDefEq state.getAppArgs[1]! endpoint.getAppArgs[1]!)
      let sameContinuation ← Meta.withNewMCtxDepth (Meta.isDefEq state.getAppArgs[2]! endpoint.getAppArgs[2]!)
      if sameStatement && sameContinuation then
        if (← getOptions).getBool `ldp.trace then logInfo m!"{state.getAppArgs[4]!}"
        evalTactic (← `(tactic| exact InternalRun.refl _))
        done := true
      else
        let statement ← Meta.withTransparency .all (Meta.whnf state.getAppArgs[1]!)
        let normalized := mkAppN runType.getAppFn (runType.getAppArgs.set! 2 (mkAppN state.getAppFn (state.getAppArgs.set! 1 statement)))
        liftMetaTactic fun current => do pure [← current.change normalized]
        evalTactic (← `(tactic| apply InternalRun.step))
        evalTactic (← `(tactic| trivial))
        evalTactic (← `(tactic| apply CC.doStep_sound))
        try evalTactic (← `(tactic| simp only [CC.doStep,$defs,*]))
        catch ex => logInfo m!"stage1 {ex.toMessageData}\n{← getMainGoal}"; throw ex
        try evalTactic (← `(tactic| first | rfl | (simp (disch := decide +kernel) only [CC.doEvalExpr,CC.PTree.gss,CC.PTree.gso,$facts,*] <;> rfl)))
        catch ex => logInfo m!"stage3 {ex.toMessageData}\n{← getMainGoal}"; throw ex
  unless done do throwError "walk_to did not reach its target"

/-- The gate temporaries the original selection chain sets on its way to the pointer path
(opcode 0, width 8, destination 12, source tag 2). -/
noncomputable def gatesEnv (le : CC.TempEnv) : CC.TempEnv :=
  ((((((((((((le.set _t'1295 (.Vint 0)).set _t'1296 (.Vint 0)).set _t'1297 (.Vint 0)).set _t'1292 (.Vint 0)).set
    _t'1293 (.Vint 0)).set _t'1294 (.Vint 0)).set _t'1289 (.Vint 0)).set _t'1290 (.Vint 0)).set _t'1291 (.Vint 0)).set
    _t'1286 (.Vint 1)).set _t'1287 (.Vint 1)).set _t'1288 (.Vint 1))

/-- With opcode 0, width 8, destination 12 and source tag 2, the original gate chain selects
the pointer path: control reaches the read of the register pointer. -/
theorem gates_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (width : le.get ___a64_alu_width = some (.Vint 8))
    (op : le.get ___a64_alu_op = some (.Vint 0))
    (tag : le.get ___a64_alu_src_tag = some (.Vint 2)) :
    ∃ n, InternalRun ge n (.State procedure tests k e le m)
      (.State procedure ptrCall (.Kseq writeCall k) e (gatesEnv le) m) := by
  walk_to [tests,ptrCall,writeCall] [width,op,tag]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddResult
