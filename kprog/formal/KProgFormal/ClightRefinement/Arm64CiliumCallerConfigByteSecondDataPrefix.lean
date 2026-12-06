import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondDone

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondDataPrefix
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
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteSecondExit.data)) none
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

theorem source : Arm64CiliumCallerConfigByteSecondExit.data =
    .Ssequence guards (.Ssequence preupdate (.Ssequence (.Sloop readBody .Sbreak) rest)) ∧
    readBody = .Ssequence offset (.Ssequence addOff (.Ssequence tag tail)) := ⟨rfl,rfl⟩

private def proveComponent : Lean.Elab.Tactic.TacticM Unit := do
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
    throwError "actual data prefix did not reach its original tag loop"
  let steps ← executePrefix
  Lean.logInfo m!"actual component run finished after {steps}; deriving observation"
  Lean.Elab.Tactic.setGoals [offGoal.mvarId!]
  Lean.Elab.Tactic.evalTactic (← `(tactic| simp (disch := decide +kernel) only [CC.PTree.gss,CC.PTree.gso] <;> first | exact ⟨rfl,rfl,rfl⟩ | exact And.intro rfl rfl | rfl | trivial))
  let both ← Lean.Meta.mkAppM ``And.intro #[runGoal,offGoal]
  let existsReached ← Lean.Meta.mkAppOptM ``Exists.intro #[some reachedTy,some reachedPred,some reached,some both]
  let proof ← Lean.Meta.mkAppOptM ``Exists.intro #[some (Lean.mkConst ``Nat),some countPred,some count,some existsReached]
  let proof ← Lean.instantiateMVars proof
  if proof.hasMVar then throwError "actual source prefix proof contains unresolved inference variables"
  originalGoal.assign proof
  Lean.Elab.Tactic.setGoals otherGoals
  Lean.logInfo m!"original second constant data component: {steps} internal source steps"

private theorem guards_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ count reached, InternalRun ge count (.State procedure guards k e le memory)
      (.State procedure .Sskip k e reached memory) ∧ reached.get ___a64_l_width__5 = le.get ___a64_l_width__5 ∧
      reached.get ___a64_load_fault__1 = le.get ___a64_load_fault__1 := by run_tac proveComponent
private theorem preupdate_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ count reached, InternalRun ge count (.State procedure preupdate k e le memory)
      (.State procedure .Sskip k e reached memory) ∧ reached.get ___a64_l_width__5 = le.get ___a64_l_width__5 ∧
      reached.get ___a64_load_fault__1 = le.get ___a64_load_fault__1 := by run_tac proveComponent
private theorem offset_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ count reached, InternalRun ge count (.State procedure offset k e le memory)
      (.State procedure .Sskip k e reached memory) ∧
      reached.get ___a64_memory_off__3 = some (CC.Val.Vlong (0#64)) ∧
      reached.get ___a64_l_width__5 = le.get ___a64_l_width__5 ∧
      reached.get ___a64_load_fault__1 = le.get ___a64_load_fault__1 := by run_tac proveComponent

private theorem enterSeq (a b : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure (.Ssequence a b) k e le memory)
      (.State procedure a (.Kseq b k) e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem skipSeq (a : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure .Sskip (.Kseq a k) e le memory)
      (.State procedure a k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem add_source : addOff = .Sset ___a64_memory_off__3
    (.Ebinop .Oadd (.Etempvar ___a64_memory_off__3 CC.tlong)
      (.Econst_int (CC.Integers.Int.repr 0) CC.tint) CC.tlong) := rfl

/-- Compose the ORIGINAL guard, preupdate and address-offset executions on an
arbitrary post-provider heap. The real source itself derives offset zero before
its next original borrowed-tag-table read. The SAME reached environment also
preserves the live original width5 through guards, preupdate and offset setup. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ count reached, InternalRun ge count
      (.State procedure Arm64CiliumCallerConfigByteSecondExit.data k e le memory)
      (.State procedure tag (continuation k) e reached memory) ∧
      reached.get ___a64_memory_off__3 = some (CC.Val.Vlong (0#64)) ∧
      reached.get ___a64_l_width__5 = le.get ___a64_l_width__5 ∧
      reached.get ___a64_load_fault__1 = le.get ___a64_load_fault__1 := by
  let afterPre := CC.Stmt.Ssequence (.Sloop readBody .Sbreak) rest
  let afterGuard := CC.Stmt.Ssequence preupdate afterPre
  let afterOff := CC.Stmt.Ssequence addOff (.Ssequence tag tail)
  let bodyK := CC.Cont.Kloop1 readBody .Sbreak (.Kseq rest k)
  let offsetK := CC.Cont.Kseq afterOff bodyK
  obtain ⟨ng,lg,hg,hgw,hgf⟩ := guards_run e le memory (.Kseq afterGuard k)
  obtain ⟨np,lp,hp,hpw,hpf⟩ := preupdate_run e lg memory (.Kseq afterPre k)
  obtain ⟨no,lo,ho,zero,how,hof⟩ := offset_run e lp memory offsetK
  let finish := lo.set ___a64_memory_off__3 (CC.Val.Vlong (0#64))
  have enterRead : InternalRun ge 2
      (.State procedure (.Sloop readBody .Sbreak) (.Kseq rest k) e lp memory)
      (.State procedure offset offsetK e lp memory) := by
    refine .step (mid := .State procedure readBody bodyK e lp memory)
      trivial (CC.doStep_sound _ _ _ _ rfl) ?_
    rw [source.2]
    exact enterSeq offset afterOff bodyK e lp memory
  have add : InternalRun ge 1
      (.State procedure addOff (.Kseq (.Ssequence tag tail) bodyK) e lo memory)
      (.State procedure .Sskip (.Kseq (.Ssequence tag tail) bodyK) e finish memory) := by
    rw [add_source]
    refine .step trivial ?_ (.refl _)
    apply CC.doStep_sound
    simp only [CC.doStep,CC.doEvalExpr,zero]
    rfl
  have afterOffset := (skipSeq afterOff bodyK e lo memory).trans
    ((enterSeq addOff (.Ssequence tag tail) bodyK e lo memory).trans
      (add.trans ((skipSeq (.Ssequence tag tail) bodyK e finish memory).trans
        (enterSeq tag tail bodyK e finish memory))))
  have complete := (enterSeq guards afterGuard k e le memory).trans
    (hg.trans ((skipSeq afterGuard k e lg memory).trans
      ((enterSeq preupdate afterPre k e lg memory).trans
        (hp.trans ((skipSeq afterPre k e lp memory).trans
          ((enterSeq (.Sloop readBody .Sbreak) rest k e lp memory).trans
            (enterRead.trans (ho.trans afterOffset))))))))
  rw [source.1]
  refine ⟨_,finish,complete,CC.PTree.gss _ _ _,?_,?_⟩
  · simp (disch := decide +kernel) only [finish,CC.PTree.gso]
    exact how.trans (hpw.trans hgw)
  · simp (disch := decide +kernel) only [finish,CC.PTree.gso]
    exact hof.trans (hpf.trans hgf)

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondDataPrefix
