import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpFault

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpComponent
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

/-- Runs a closed statement of the label20 pair load (constants and temporaries
it sets itself) to `Sskip` and proves the listed facts about the reached
temporary environment. -/
def proveComponent : Lean.Elab.Tactic.TacticM Unit := do
  let originalGoal ← Lean.Elab.Tactic.getMainGoal
  let otherGoals := (← Lean.Elab.Tactic.getGoals).tail
  let target ← originalGoal.getType
  let countPred := target.getAppArgs[1]!
  let count ← Lean.Meta.mkFreshExprMVar (Lean.mkConst ``Nat) (kind := .natural)
  let inner ← Lean.Meta.whnf (Lean.mkApp countPred count)
  let reachedTy := inner.getAppArgs[0]!
  let reachedPred := inner.getAppArgs[1]!
  let reached ← Lean.Meta.mkFreshExprMVar reachedTy (kind := .natural)
  let pair ← Lean.Meta.whnf (Lean.mkApp reachedPred reached)
  let runGoal ← Lean.Meta.mkFreshExprSyntheticOpaqueMVar pair.getAppArgs[0]!
  let offGoal ← Lean.Meta.mkFreshExprSyntheticOpaqueMVar pair.getAppArgs[1]!
  Lean.Elab.Tactic.setGoals [runGoal.mvarId!]
  let executePrefix : Lean.Elab.Tactic.TacticM Nat := do
    for index in [:400] do
      let goal ← Lean.Elab.Tactic.getMainGoal
      let runType ← Lean.Meta.withTransparency .reducible (Lean.Meta.whnf (← goal.getType))
      unless runType.isAppOfArity ``InternalRun 4 do throwError "actual data-prefix run goal changed: {← Lean.Meta.ppExpr runType}"
      let state ← Lean.Meta.withTransparency .all (Lean.Meta.whnf runType.getAppArgs[2]!)
      unless state.isAppOfArity ``CC.State.State 6 do throwError "actual data prefix reached non-source state"
      let endpoint ← Lean.Meta.withTransparency .all (Lean.Meta.whnf runType.getAppArgs[3]!)
      let sameStatement ← Lean.Meta.withNewMCtxDepth (Lean.Meta.isDefEq state.getAppArgs[1]! endpoint.getAppArgs[1]!)
      let sameContinuation ← Lean.Meta.withNewMCtxDepth (Lean.Meta.isDefEq state.getAppArgs[2]! endpoint.getAppArgs[2]!)
      if sameStatement && sameContinuation then
        Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))
        return index
      let statement ← Lean.Meta.withTransparency .all (Lean.Meta.whnf state.getAppArgs[1]!)
      if statement.isAppOfArity ``CC.Stmt.Sset 2 then
        pure ()
      else
        pure ()
      let normalizedState := Lean.mkAppN state.getAppFn (state.getAppArgs.set! 1 statement)
      let normalizedType := Lean.mkAppN runType.getAppFn (runType.getAppArgs.set! 2 normalizedState)
      Lean.Elab.Tactic.liftMetaTactic fun current => do
        pure [← current.change normalizedType]
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic| simp (disch := decide +kernel) only [CC.doStep,CC.doEvalExpr,CC.PTree.gss,CC.PTree.gso] <;> rfl))
    throwError "actual label20 pair-load component did not reach its original tag loop"
  let steps ← executePrefix
  Lean.Elab.Tactic.setGoals [offGoal.mvarId!]
  Lean.Elab.Tactic.evalTactic (← `(tactic| simp (disch := decide +kernel) only [CC.PTree.gss,CC.PTree.gso] <;> first | exact And.intro rfl rfl | rfl | trivial))
  let both ← Lean.Meta.mkAppM ``And.intro #[runGoal,offGoal]
  let existsReached ← Lean.Meta.mkAppOptM ``Exists.intro #[some reachedTy,some reachedPred,some reached,some both]
  let proof ← Lean.Meta.mkAppOptM ``Exists.intro #[some (Lean.mkConst ``Nat),some countPred,some count,some existsReached]
  let proof ← Lean.instantiateMVars proof
  if proof.hasMVar then throwError "actual source prefix proof contains unresolved inference variables"
  originalGoal.assign proof
  Lean.Elab.Tactic.setGoals otherGoals


syntax (name := ldpComponent) "ldp_component" : tactic
open Lean Elab Tactic in
@[tactic ldpComponent] def evalLdpComponent : Tactic := fun _ => proveComponent

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpComponent
