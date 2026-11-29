import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteFaultExit

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteDataRoute
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  guards : CC.Stmt
  preupdate : CC.Stmt
  readBody : CC.Stmt
  offset : CC.Stmt
  addOff : CC.Stmt
  tag : CC.Stmt
  tail : CC.Stmt
  rest : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual post-kind6 data sequence changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteFaultExit.data)) none
    let a ← peel original
    let b ← peel a[1]!
    let c ← peel b[1]!
    let read ← Lean.Meta.withTransparency .all (Lean.Meta.whnf c[0]!)
    unless read.isAppOfArity ``CC.Stmt.Sloop 2 do throwError "actual data read loop changed"
    let body ← peel read.getAppArgs[0]!
    let offRest ← peel body[1]!
    let tagRest ← peel offRest[1]!
    Lean.Elab.Tactic.closeMainGoal `actual_data_prefix_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[a[0]!,b[0]!,read.getAppArgs[0]!,body[0]!,offRest[0]!,tagRest[0]!,tagRest[1]!,c[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_data_prefix_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def guards : CC.Stmt := by run_tac cache (← `(parts.guards))
private noncomputable def preupdate : CC.Stmt := by run_tac cache (← `(parts.preupdate))
private noncomputable def readBody : CC.Stmt := by run_tac cache (← `(parts.readBody))
private noncomputable def addOff : CC.Stmt := by run_tac cache (← `(parts.addOff))
private noncomputable def rest : CC.Stmt := by run_tac cache (← `(parts.rest))
private noncomputable def offset : CC.Stmt := by run_tac cache (← `(parts.offset))
noncomputable def tag : CC.Stmt := by run_tac cache (← `(parts.tag))
noncomputable def tail : CC.Stmt := by run_tac cache (← `(parts.tail))

noncomputable def continuation (k : CC.Cont) : CC.Cont :=
  .Kseq tail (.Kloop1 readBody .Sbreak (.Kseq rest k))

theorem source : Arm64CiliumCallerConfigByteFaultExit.data =
    .Ssequence guards (.Ssequence preupdate (.Ssequence (.Sloop readBody .Sbreak) rest)) ∧
    readBody = .Ssequence offset (.Ssequence addOff (.Ssequence tag tail)) ∧
    tag = .Sloop (.Ssequence s_trusted_arm64_arm64_sim_xdp_633 s_trusted_arm64_arm64_sim_xdp_634) .Sbreak := ⟨rfl,rfl,rfl⟩

/-- Execute the ORIGINAL constant-address setup, unsupported-form guards and
preupdate gates on the arbitrary post-provider heap. The source itself derives
zero memory offset before its next real borrowed-tag-table read. No completed
reader execution, heap identity, fault-free provider or native result is supplied. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ count reached, InternalRun ge count
      (.State procedure Arm64CiliumCallerConfigByteFaultExit.data k e le memory)
      (.State procedure tag (continuation k) e reached memory) ∧
      reached.get ___a64_memory_off__2 = some (CC.Val.Vlong (0#64)) := by
  run_tac do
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
      let wanted ← Lean.Elab.Term.elabTerm (← `(tag)) (some (Lean.mkConst ``CC.Stmt))
      for index in [:180] do
        let goal ← Lean.Elab.Tactic.getMainGoal
        let runType ← Lean.Meta.withTransparency .reducible (Lean.Meta.whnf (← goal.getType))
        unless runType.isAppOfArity ``InternalRun 4 do throwError "actual data-prefix run goal changed: {← Lean.Meta.ppExpr runType}"
        let state ← Lean.Meta.withTransparency .all (Lean.Meta.whnf runType.getAppArgs[2]!)
        unless state.isAppOfArity ``CC.State.State 6 do throwError "actual data prefix reached non-source state"
        if ← Lean.Meta.withNewMCtxDepth (Lean.Meta.isDefEq state.getAppArgs[1]! wanted) then
          Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))
          return index
        let statement ← Lean.Meta.withTransparency .all (Lean.Meta.whnf state.getAppArgs[1]!)
        let normalizedState := Lean.mkAppN state.getAppFn (state.getAppArgs.set! 1 statement)
        let normalizedType := Lean.mkAppN runType.getAppFn (runType.getAppArgs.set! 2 normalizedState)
        Lean.Elab.Tactic.liftMetaTactic fun current => do
          pure [← current.change normalizedType]
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
        Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
        Lean.Elab.Tactic.evalTactic (← `(tactic| simp (disch := decide +kernel) only [CC.doStep,CC.doEvalExpr,CC.PTree.gss,CC.PTree.gso] <;> rfl))
      throwError "actual data prefix did not reach its original tag loop"
    let steps ← executePrefix
    Lean.Elab.Tactic.setGoals [offGoal.mvarId!]
    Lean.Elab.Tactic.evalTactic (← `(tactic| rfl))
    let both ← Lean.Meta.mkAppM ``And.intro #[runGoal,offGoal]
    let existsReached ← Lean.Meta.mkAppOptM ``Exists.intro #[some reachedTy,some reachedPred,some reached,some both]
    let proof ← Lean.Meta.mkAppOptM ``Exists.intro #[some (Lean.mkConst ``Nat),some countPred,some count,some existsReached]
    let proof ← Lean.instantiateMVars proof
    if proof.hasMVar then throwError "actual source prefix proof contains unresolved inference variables"
    originalGoal.assign proof
    Lean.Elab.Tactic.setGoals otherGoals
    Lean.logInfo m!"original constant data prefix: {steps} internal source steps"

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteDataRoute
