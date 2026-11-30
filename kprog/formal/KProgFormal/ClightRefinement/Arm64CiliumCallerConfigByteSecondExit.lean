import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondInput

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondExit
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  data : CC.Stmt
  writeFault : CC.Stmt
  mainBody : CC.Stmt
  copyFault : CC.Stmt
  faultBody : CC.Stmt
  mainTail : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual second-byte fault exit changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteSecondTag.checkContinuation CC.Cont.Kstop)) none
    let copy ← peel original ``CC.Cont.Kseq 2
    let loop ← peel copy[1]! ``CC.Cont.Kloop1 3
    let next ← peel loop[2]! ``CC.Cont.Kseq 2
    let body ← peel next[0]! ``CC.Stmt.Ssequence 2
    let choose ← peel body[0]! ``CC.Stmt.Sifthenelse 3
    let fault ← peel choose[1]! ``CC.Stmt.Ssequence 2
    let main ← peel next[1]! ``CC.Cont.Kloop1 3
    Lean.Elab.Tactic.closeMainGoal `actual_byte_fault_exit_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[body[1]!,fault[0]!,main[0]!,copy[0]!,loop[0]!,next[0]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_byte_fault_exit_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def data : CC.Stmt := by run_tac cache (← `(parts.data))
noncomputable def writeFault : CC.Stmt := by run_tac cache (← `(parts.writeFault))
private noncomputable def mainBody : CC.Stmt := by run_tac cache (← `(parts.mainBody))
private noncomputable def copyFault : CC.Stmt := by run_tac cache (← `(parts.copyFault))
private noncomputable def faultBody : CC.Stmt := by run_tac cache (← `(parts.faultBody))
private noncomputable def mainTail : CC.Stmt := by run_tac cache (← `(parts.mainTail))
noncomputable def continuation (k : CC.Cont) : CC.Cont :=
  .Kloop1 mainBody .Sbreak (Arm64CiliumCallerConfigByteSecondWidth.continuation k)
noncomputable def faultContinuation (k : CC.Cont) : CC.Cont :=
  .Kseq .Sbreak (.Kseq data (continuation k))
noncomputable def resultEnv (le : CC.TempEnv) (cell : CC.Block) (answer : BitVec 64) : CC.TempEnv :=
  (Arm64CiliumCallerConfigByteSecondInput.resultEnv le cell answer).set ___a64_load_fault__1
    (CC.Val.Vint (if answer = (0#64) then 0 else 1))

private theorem continuation_source (k : CC.Cont) :
    Arm64CiliumCallerConfigByteSecondTag.checkContinuation k =
      .Kseq copyFault (.Kloop1 faultBody .Sbreak (.Kseq mainTail (continuation k))) := rfl
private theorem copy_source : copyFault =
    .Sset ___a64_load_fault__1 (.Etempvar ___a64_fault_result__2 CC.tint) := rfl
private theorem tail_source : mainTail =
    .Ssequence (.Sifthenelse (.Etempvar ___a64_load_fault__1 CC.tint)
      (.Ssequence writeFault .Sbreak) .Sskip) data := rfl

private theorem copy_value (e : CC.Env) (le : CC.TempEnv) (cell : CC.Block)
    (memory : CC.Mem) (answer : BitVec 64) :
    CC.doEvalExpr ge e (Arm64CiliumCallerConfigByteSecondInput.resultEnv le cell answer) memory
      (.Etempvar ___a64_fault_result__2 CC.tint) =
      some (CC.Val.Vint (if answer = (0#64) then 0 else 1)) := by
  simp only [CC.doEvalExpr,Arm64CiliumCallerConfigByteSecondInput.resultEnv,CC.PTree.gss]

private theorem choose_value (le : CC.TempEnv) (cell : CC.Block)
    (answer : BitVec 64) :
    (resultEnv le cell answer).get ___a64_load_fault__1 =
      some (CC.Val.Vint (if answer = (0#64) then 0 else 1)) := CC.PTree.gss _ _ _
private theorem bool_int (memory : CC.Mem) :
    CC.Cop.boolVal (CC.Val.Vint 0) CC.tint memory = some false ∧
    CC.Cop.boolVal (CC.Val.Vint 1) CC.tint memory = some true := ⟨rfl,rfl⟩

private theorem reach (e : CC.Env) (le : CC.TempEnv) (cell : CC.Block) (k : CC.Cont)
    (memory : CC.Mem) (answer : BitVec 64) :
    InternalRun ge 6
      (.State procedure .Sskip (Arm64CiliumCallerConfigByteSecondTag.checkContinuation k) e
        (Arm64CiliumCallerConfigByteSecondInput.resultEnv le cell answer) memory)
      (.State procedure (.Sifthenelse (.Etempvar ___a64_load_fault__1 CC.tint)
        (.Ssequence writeFault .Sbreak) .Sskip) (.Kseq data (continuation k)) e
        (resultEnv le cell answer) memory) := by
  let start := Arm64CiliumCallerConfigByteSecondInput.resultEnv le cell answer
  let finish := resultEnv le cell answer
  let outer := CC.Cont.Kseq mainTail (continuation k)
  let loop := CC.Cont.Kloop1 faultBody .Sbreak outer
  rw [continuation_source]
  refine InternalRun.step (mid := .State procedure copyFault loop e start memory)
    trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine InternalRun.step (mid := .State procedure .Sskip loop e finish memory)
    trivial ?_ ?_
  · apply CC.doStep_sound
    rw [copy_source]
    simp only [CC.doStep,start,copy_value e le cell memory answer]
    rfl
  refine InternalRun.step (mid := .State procedure .Sbreak
    (.Kloop2 faultBody .Sbreak outer) e finish memory)
    trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine InternalRun.step (mid := .State procedure .Sskip outer e finish memory)
    trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine InternalRun.step (mid := .State procedure mainTail (continuation k) e finish memory)
    trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [tail_source]
  exact InternalRun.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

private theorem skip_next (f : CC.Function) (statement : CC.Stmt) (k : CC.Cont)
    (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State f .Sskip (.Kseq statement k) e le memory)
      (.State f statement k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem sequence_next (f : CC.Function) (a b : CC.Stmt) (k : CC.Cont)
    (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State f (.Ssequence a b) k e le memory)
      (.State f a (.Kseq b k) e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

/-- The actual post-provider loop exit copies the derived fault bit and reaches
EITHER the unchanged byte-load body OR the original fault writer. The returned
heap is arbitrary in both cases. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (cell : CC.Block) (k : CC.Cont)
    (supplied : CC.Mem) (answer : BitVec 64) :
    InternalRun ge 8
      (.State procedure .Sskip (Arm64CiliumCallerConfigByteSecondTag.checkContinuation k) e
        (Arm64CiliumCallerConfigByteSecondInput.resultEnv le cell answer) supplied)
      (if answer = (0#64) then
        .State procedure data (continuation k) e (resultEnv le cell answer) supplied
       else
        .State procedure writeFault (faultContinuation k) e (resultEnv le cell answer) supplied) := by
  have beginning := reach e le cell k supplied answer
  refine beginning.trans (m := 2) ?_
  by_cases zero : answer = (0#64)
  · rw [if_pos zero]
    have read : (resultEnv le cell answer).get ___a64_load_fault__1 = some (CC.Val.Vint 0) := by
      simpa only [if_pos zero] using choose_value le cell answer
    refine InternalRun.step (mid := .State procedure .Sskip (.Kseq data (continuation k)) e
      (resultEnv le cell answer) supplied) trivial ?_ ?_
    · apply CC.doStep_sound
      simp only [CC.doStep,CC.doEvalExpr,read,CC.typeof,(bool_int supplied).1]
      rfl
    exact skip_next procedure data (continuation k) e (resultEnv le cell answer) supplied
  · rw [if_neg zero]
    have read : (resultEnv le cell answer).get ___a64_load_fault__1 = some (CC.Val.Vint 1) := by
      simpa only [if_neg zero] using choose_value le cell answer
    refine InternalRun.step (mid := .State procedure (.Ssequence writeFault .Sbreak)
      (.Kseq data (continuation k)) e (resultEnv le cell answer) supplied) trivial ?_ ?_
    · apply CC.doStep_sound
      simp only [CC.doStep,CC.doEvalExpr,read,CC.typeof,(bool_int supplied).2]
      rfl
    exact sequence_next procedure writeFault .Sbreak (.Kseq data (continuation k)) e
      (resultEnv le cell answer) supplied

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondExit
