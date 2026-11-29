import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteInput

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteFaultExit
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  data : CC.Stmt
  writeFault : CC.Stmt
  mainBody : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual byte-load fault exit changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigBytePrefix.checkContinuation CC.Cont.Kstop)) none
    let copy ← peel original ``CC.Cont.Kseq 2
    let loop ← peel copy[1]! ``CC.Cont.Kloop1 3
    let next ← peel loop[2]! ``CC.Cont.Kseq 2
    let body ← peel next[0]! ``CC.Stmt.Ssequence 2
    let choose ← peel body[0]! ``CC.Stmt.Sifthenelse 3
    let fault ← peel choose[1]! ``CC.Stmt.Ssequence 2
    let main ← peel next[1]! ``CC.Cont.Kloop1 3
    Lean.Elab.Tactic.closeMainGoal `actual_byte_fault_exit_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[body[1]!,fault[0]!,main[0]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_byte_fault_exit_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def data : CC.Stmt := by run_tac cache (← `(parts.data))
noncomputable def writeFault : CC.Stmt := by run_tac cache (← `(parts.writeFault))
private noncomputable def mainBody : CC.Stmt := by run_tac cache (← `(parts.mainBody))
noncomputable def continuation (k : CC.Cont) : CC.Cont :=
  .Kloop1 mainBody .Sbreak (Arm64CiliumCallerConfigBytePrefix.continuation k)
noncomputable def faultContinuation (k : CC.Cont) : CC.Cont :=
  .Kseq .Sbreak (.Kseq data (continuation k))
noncomputable def resultEnv (le : CC.TempEnv) (cell : CC.Block) (answer : BitVec 64) : CC.TempEnv :=
  (Arm64CiliumCallerConfigByteInput.resultEnv le cell answer).set ___a64_load_fault
    (CC.Val.Vint (if answer = (0#64) then 0 else 1))

private theorem bool_int (memory : CC.Mem) :
    CC.Cop.boolVal (CC.Val.Vint 0) CC.tint memory = some false ∧
    CC.Cop.boolVal (CC.Val.Vint 1) CC.tint memory = some true := ⟨rfl,rfl⟩

/-- The actual post-provider loop exit copies the derived fault bit and reaches
EITHER the unchanged byte-load body OR the original fault writer. The returned
heap is arbitrary in both cases. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (cell : CC.Block) (k : CC.Cont)
    (supplied : CC.Mem) (answer : BitVec 64) :
    InternalRun ge 8
      (.State procedure .Sskip (Arm64CiliumCallerConfigBytePrefix.checkContinuation k) e
        (Arm64CiliumCallerConfigByteInput.resultEnv le cell answer) supplied)
      (if answer = (0#64) then
        .State procedure data (continuation k) e (resultEnv le cell answer) supplied
       else
        .State procedure writeFault (faultContinuation k) e (resultEnv le cell answer) supplied) := by
  by_cases zero : answer = (0#64)
  all_goals simp only [zero,ite_true,ite_false]
  all_goals
    run_tac do
      for _ in [:8] do
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
        Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
        Lean.Elab.Tactic.evalTactic (← `(tactic|
          simp only [CC.doStep,Arm64CiliumCallerConfigByteInput.resultEnv,CC.doEvalExpr,
            CC.PTree.gss,CC.PTree.gso,($(Lean.mkIdent `zero)),CC.typeof,
            (bool_int $(Lean.mkIdent `supplied)).1,(bool_int $(Lean.mkIdent `supplied)).2,ite_true,ite_false,Bool.false_eq_true] <;> rfl))
      Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteFaultExit
