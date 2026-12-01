import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondPair

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondPost
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  writeback : CC.Stmt
  guard : CC.Expr
  other : CC.Stmt
  zero : CC.Stmt
  mainBody : CC.Stmt
  outerBody : CC.Stmt
  rest : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "original byte post-index/loop exit changed"
      pure node.getAppArgs
    let fullBody ← Lean.Elab.Term.elabTerm (← `(s_trusted_arm64_arm64_sim_xdp_868)) none
    let body ← peel fullBody ``CC.Stmt.Ssequence 2
    let writeback ← peel body[1]! ``CC.Stmt.Sifthenelse 3
    let prepared ← peel body[0]! ``CC.Stmt.Ssequence 2
    let decision ← peel prepared[0]! ``CC.Stmt.Sifthenelse 3
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteSecondExit.continuation CC.Cont.Kstop)) none
    let main ← peel original ``CC.Cont.Kloop1 3
    let outer ← peel main[2]! ``CC.Cont.Kloop1 3
    let seq ← peel outer[2]! ``CC.Cont.Kseq 2
    let tail ← peel seq[0]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_byte_post_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[writeback[1]!,decision[0]!,decision[1]!,decision[2]!,main[0]!,outer[0]!,tail[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_byte_post_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def writeback : CC.Stmt := by run_tac cache (← `(parts.writeback))
private noncomputable def guard : CC.Expr := by run_tac cache (← `(parts.guard))
private noncomputable def other : CC.Stmt := by run_tac cache (← `(parts.other))
private noncomputable def zero : CC.Stmt := by run_tac cache (← `(parts.zero))
private noncomputable def mainBody : CC.Stmt := by run_tac cache (← `(parts.mainBody))
private noncomputable def outerBody : CC.Stmt := by run_tac cache (← `(parts.outerBody))
noncomputable def rest : CC.Stmt := by run_tac cache (← `(parts.rest))
private noncomputable def body : CC.Stmt := .Ssequence
  (.Ssequence (.Sifthenelse guard other zero)
    (.Sset ___a64_l_pp__7 (.Ecast (.Etempvar _t'877 CC.tulong) CC.tlong)))
  (.Sifthenelse (.Ebinop .One (.Etempvar ___a64_l_pp__7 CC.tlong)
    (.Econst_int (CC.Integers.Int.repr 0) CC.tint) CC.tint) writeback .Sskip)

theorem source (k : CC.Cont) :
    Arm64CiliumCallerConfigByteSecondWriterReady.post = .Sloop body .Sbreak ∧
    zero = .Sset _t'877 (.Ecast (.Econst_int (CC.Integers.Int.repr 0) CC.tint) CC.tulong) ∧
    Arm64CiliumCallerConfigByteSecondExit.continuation k =
      .Kloop1 mainBody .Sbreak (.Kloop1 outerBody .Sbreak
        (.Kseq (.Ssequence (.Sgoto _arm64_l_20) rest)
          (Arm64CiliumCallerConfigByteCBZContinue.outer (CC.callCont k)))) := ⟨rfl,rfl,rfl⟩
noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  (le.set _t'877 (.Vlong (0#64))).set ___a64_l_pp__7 (.Vlong (0#64))
private theorem guard_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory guard = some (.Vint (0#32)) := rfl
private theorem zero_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 0) CC.tint) CC.tulong) =
      some (.Vlong (0#64)) := rfl
private theorem zero_cast : CC.Cop.castIntLong .Signed (CC.Integers.Int.repr 0) = 0#64 := rfl
private theorem cast_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get _t'877 = some (.Vlong (0#64))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar _t'877 CC.tulong) CC.tlong) =
      some (.Vlong (0#64)) := by simp only [CC.doEvalExpr,read]; rfl
private theorem compare_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_pp__7 = some (.Vlong (0#64))) :
    CC.doEvalExpr ge e le memory (.Ebinop .One (.Etempvar ___a64_l_pp__7 CC.tlong)
      (.Econst_int (CC.Integers.Int.repr 0) CC.tint) CC.tint) = some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem bools (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (0#32)) CC.tuint memory = some false ∧
    CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false := ⟨rfl,rfl⟩

/-- Original post-index flag is decoded from the original fixed instruction
expression. Its zero result skips all pointer writeback, retaining the heap. -/
theorem post_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 11 (.State procedure Arm64CiliumCallerConfigByteSecondWriterReady.post k e le memory)
      (.State procedure .Sskip k e (resultEnv le) memory) := by
  rw [(source k).1]
  run_tac do
    for _ in [:11] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic|
        simp only [body,CC.doStep,guard_value,zero,zero_value,zero_cast,cast_value,compare_value,CC.typeof,
          (bools $(Lean.mkIdent `memory)).1,(bools $(Lean.mkIdent `memory)).2,CC.PTree.gss] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

/-- Leave both ORIGINAL LOAD loops and reach its actual goto label20, without
inventing a completed branch execution or changing the current heap. -/
theorem leave (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 17
      (.State procedure Arm64CiliumCallerConfigByteSecondWriterReady.post
        (Arm64CiliumCallerConfigByteSecondExit.continuation k) e le memory)
      (.State procedure (.Sgoto _arm64_l_20) (.Kseq rest (Arm64CiliumCallerConfigByteCBZContinue.outer (CC.callCont k))) e (resultEnv le) memory) := by
  have first := post_run e le memory (Arm64CiliumCallerConfigByteSecondExit.continuation k)
  have exit : InternalRun ge 6
      (.State procedure .Sskip (Arm64CiliumCallerConfigByteSecondExit.continuation k) e (resultEnv le) memory)
      (.State procedure (.Sgoto _arm64_l_20) (.Kseq rest (Arm64CiliumCallerConfigByteCBZContinue.outer (CC.callCont k))) e (resultEnv le) memory) := by
    rw [(source k).2.2]
    run_tac do
      for _ in [:6] do
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
        Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
        Lean.Elab.Tactic.evalTactic (← `(tactic| rfl))
      Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))
  exact first.trans exit

theorem frame (le : CC.TempEnv) (id : CC.Ident) (notTemporary : id ≠ _t'877)
    (notPostIndex : id ≠ ___a64_l_pp__7) : (resultEnv le).get id = le.get id := by
  simp only [resultEnv,CC.PTree.gso _ _ _ _ notPostIndex.symm,CC.PTree.gso _ _ _ _ notTemporary.symm]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondPost
