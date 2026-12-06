import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteDataRead

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteTagPrefix
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  readBody : CC.Stmt
  rest : CC.Stmt
  metadataBody : CC.Stmt
  offset : CC.Stmt
  addOff : CC.Stmt
  tag : CC.Stmt
  tagBody : CC.Stmt
  tail : CC.Stmt
  writer : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "original loaded byte metadata prefix changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteDataRoute.continuation CC.Cont.Kstop)) none
    let seq ← peel original ``CC.Cont.Kseq 2
    let readLoop ← peel seq[1]! ``CC.Cont.Kloop1 3
    let next ← peel readLoop[2]! ``CC.Cont.Kseq 2
    let rest ← peel next[0]! ``CC.Stmt.Ssequence 2
    let loop ← peel rest[0]! ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let offRest ← peel body[1]! ``CC.Stmt.Ssequence 2
    let tagRest ← peel offRest[1]! ``CC.Stmt.Ssequence 2
    let tagLoop ← peel tagRest[0]! ``CC.Stmt.Sloop 2
    Lean.Elab.Tactic.closeMainGoal `actual_metadata_prefix_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[readLoop[0]!,next[0]!,loop[0]!,body[0]!,offRest[0]!,tagRest[0]!,tagLoop[0]!,tagRest[1]!,rest[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_metadata_prefix_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def readBody : CC.Stmt := by run_tac cache (← `(parts.readBody))
private noncomputable def rest : CC.Stmt := by run_tac cache (← `(parts.rest))
private noncomputable def metadataBody : CC.Stmt := by run_tac cache (← `(parts.metadataBody))
private noncomputable def offset : CC.Stmt := by run_tac cache (← `(parts.offset))
private noncomputable def addOff : CC.Stmt := by run_tac cache (← `(parts.addOff))
noncomputable def tag : CC.Stmt := by run_tac cache (← `(parts.tag))
noncomputable def tagBody : CC.Stmt := by run_tac cache (← `(parts.tagBody))
noncomputable def tail : CC.Stmt := by run_tac cache (← `(parts.tail))
noncomputable def writer : CC.Stmt := by run_tac cache (← `(parts.writer))
noncomputable def afterRead (k : CC.Cont) : CC.Cont := .Kloop1 readBody .Sbreak (.Kseq rest k)
noncomputable def continuation (k : CC.Cont) : CC.Cont := .Kseq tail (.Kloop1 metadataBody .Sbreak (.Kseq writer k))

theorem source (k : CC.Cont) :
    Arm64CiliumCallerConfigByteDataRoute.continuation k = .Kseq Arm64CiliumCallerConfigByteDataRoute.tail (afterRead k) ∧
    rest = .Ssequence (.Sloop metadataBody .Sbreak) writer ∧
    metadataBody = .Ssequence offset (.Ssequence addOff (.Ssequence tag tail)) ∧
    tag = .Sloop tagBody .Sbreak := ⟨rfl,rfl,rfl,rfl⟩

private def proveOffset : Lean.Elab.Tactic.TacticM Unit := do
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
    for index in [:180] do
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
        Lean.logInfo m!"actual component step {index}: set {← Lean.Meta.ppExpr statement.getAppArgs[0]!}"
      else
        Lean.logInfo m!"actual component step {index}: {statement.getAppFn.constName!}"
      let normalizedState := Lean.mkAppN state.getAppFn (state.getAppArgs.set! 1 statement)
      let normalizedType := Lean.mkAppN runType.getAppFn (runType.getAppArgs.set! 2 normalizedState)
      Lean.Elab.Tactic.liftMetaTactic fun current => do
        pure [← current.change normalizedType]
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic| simp (disch := decide +kernel) only [CC.doStep,CC.doEvalExpr,CC.PTree.gss,CC.PTree.gso] <;> rfl))
    throwError "original metadata offset did not finish"
  let steps ← executePrefix
  Lean.logInfo m!"actual component run finished after {steps}; deriving observation"
  Lean.Elab.Tactic.setGoals [offGoal.mvarId!]
  Lean.Elab.Tactic.evalTactic (← `(tactic| simp (disch := decide +kernel) only [CC.PTree.gss,CC.PTree.gso] <;> first | rfl | trivial))
  let both ← Lean.Meta.mkAppM ``And.intro #[runGoal,offGoal]
  let existsReached ← Lean.Meta.mkAppOptM ``Exists.intro #[some reachedTy,some reachedPred,some reached,some both]
  let proof ← Lean.Meta.mkAppOptM ``Exists.intro #[some (Lean.mkConst ``Nat),some countPred,some count,some existsReached]
  let proof ← Lean.instantiateMVars proof
  if proof.hasMVar then throwError "actual source prefix proof contains unresolved inference variables"
  originalGoal.assign proof
  Lean.Elab.Tactic.setGoals otherGoals
  Lean.logInfo m!"original metadata offset component: {steps} internal source steps"

private theorem offset_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ count reached, InternalRun ge count (.State procedure offset k e le memory)
      (.State procedure .Sskip k e reached memory) ∧
      (reached.get ___a64_mrt_off__2,reached.get ___a64_load_value,reached.get ___a64_l_width__4) =
        (some (CC.Val.Vlong (0#64)),le.get ___a64_load_value,le.get ___a64_l_width__4) ∧
      reached.get ___a64_load_fault = le.get ___a64_load_fault := by run_tac proveOffset
private theorem enterSeq (a b : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure (.Ssequence a b) k e le memory) (.State procedure a (.Kseq b k) e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem skipSeq (a : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure .Sskip (.Kseq a k) e le memory) (.State procedure a k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem add_source : addOff = .Sset ___a64_mrt_off__2
    (.Ebinop .Oadd (.Etempvar ___a64_mrt_off__2 CC.tlong)
      (.Econst_int (CC.Integers.Int.repr 0) CC.tint) CC.tlong) := rfl

/-- Leave the ORIGINAL data-read loop and execute the ORIGINAL metadata address
setup on the actual post-copy heap. The source derives zero metadata offset and
preserves both the loaded value and the live width before its next real tag read. -/
theorem execute_observed (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ count reached, InternalRun ge count (.State procedure .Sskip (afterRead k) e le memory)
      (.State procedure tag (continuation k) e reached memory) ∧
      (reached.get ___a64_mrt_off__2,reached.get ___a64_load_value,reached.get ___a64_l_width__4) =
        (some (CC.Val.Vlong (0#64)),le.get ___a64_load_value,le.get ___a64_l_width__4) ∧
      reached.get ___a64_load_fault = le.get ___a64_load_fault := by
  let bodyK := CC.Cont.Kloop1 metadataBody .Sbreak (.Kseq writer k)
  let afterOff := CC.Stmt.Ssequence addOff (.Ssequence tag tail)
  let offsetK := CC.Cont.Kseq afterOff bodyK
  obtain ⟨count,reached,run,observed,fault⟩ := offset_run e le memory offsetK
  have zero : reached.get ___a64_mrt_off__2 = some (CC.Val.Vlong (0#64)) := congrArg Prod.fst observed
  have scalar := congrArg (fun p : Option CC.Val × Option CC.Val × Option CC.Val => p.2.1) observed
  have width := congrArg (fun p : Option CC.Val × Option CC.Val × Option CC.Val => p.2.2) observed
  let finish := reached.set ___a64_mrt_off__2 (CC.Val.Vlong (0#64))
  have lead : InternalRun ge 6 (.State procedure .Sskip (afterRead k) e le memory)
      (.State procedure offset offsetK e le memory) := by
    refine .step (mid := .State procedure .Sbreak (.Kloop2 readBody .Sbreak (.Kseq rest k)) e le memory)
      trivial (CC.doStep_sound _ _ _ _ rfl) ?_
    refine .step (mid := .State procedure .Sskip (.Kseq rest k) e le memory)
      trivial (CC.doStep_sound _ _ _ _ rfl) ?_
    refine .step (mid := .State procedure rest k e le memory)
      trivial (CC.doStep_sound _ _ _ _ rfl) ?_
    rw [(source k).2.1]
    refine .step (mid := .State procedure (.Sloop metadataBody .Sbreak) (.Kseq writer k) e le memory)
      trivial (CC.doStep_sound _ _ _ _ rfl) ?_
    refine .step (mid := .State procedure metadataBody bodyK e le memory)
      trivial (CC.doStep_sound _ _ _ _ rfl) ?_
    rw [(source k).2.2.1]
    exact enterSeq offset afterOff bodyK e le memory
  have add : InternalRun ge 1 (.State procedure addOff (.Kseq (.Ssequence tag tail) bodyK) e reached memory)
      (.State procedure .Sskip (.Kseq (.Ssequence tag tail) bodyK) e finish memory) := by
    rw [add_source]
    refine .step trivial ?_ (.refl _)
    apply CC.doStep_sound
    simp only [CC.doStep,CC.doEvalExpr,zero]
    rfl
  have exit := (skipSeq afterOff bodyK e reached memory).trans
    ((enterSeq addOff (.Ssequence tag tail) bodyK e reached memory).trans
      (add.trans ((skipSeq (.Ssequence tag tail) bodyK e finish memory).trans
        (enterSeq tag tail bodyK e finish memory))))
  refine ⟨_,finish,lead.trans (run.trans exit),?_⟩
  constructor
  · exact Prod.ext (CC.PTree.gss _ _ _) (Prod.ext
      ((CC.PTree.gso _ _ _ _ (by decide +kernel : ___a64_mrt_off__2 ≠ ___a64_load_value)).trans scalar)
      ((CC.PTree.gso _ _ _ _ (by decide +kernel : ___a64_mrt_off__2 ≠ ___a64_l_width__4)).trans width))
  · exact (CC.PTree.gso _ _ _ _ (by decide +kernel : ___a64_mrt_off__2 ≠ ___a64_load_fault)).trans fault

theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ count reached, InternalRun ge count (.State procedure .Sskip (afterRead k) e le memory)
      (.State procedure tag (continuation k) e reached memory) ∧
      (reached.get ___a64_mrt_off__2,reached.get ___a64_load_value,reached.get ___a64_l_width__4) =
        (some (CC.Val.Vlong (0#64)),le.get ___a64_load_value,le.get ___a64_l_width__4) := by
  obtain ⟨count,reached,run,observed,_⟩ := execute_observed e le memory k
  exact ⟨count,reached,run,observed⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteTagPrefix
