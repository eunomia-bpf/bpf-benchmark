import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondInput

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondExit
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  data : CC.Stmt
  after : CC.Stmt
  mainBody : CC.Stmt
  copyFault : CC.Stmt
  faultBody : CC.Stmt
  mainTail : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual byte-load fault exit changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteSecondTag.checkContinuation CC.Cont.Kstop)) none
    let copy ← peel original ``CC.Cont.Kseq 2
    let loop ← peel copy[1]! ``CC.Cont.Kloop1 3
    let next ← peel loop[2]! ``CC.Cont.Kseq 2
    let value ← peel next[0]! ``CC.Stmt.Ssequence 2
    let preserve ← peel value[1]! ``CC.Stmt.Ssequence 2
    let tag ← peel preserve[1]! ``CC.Stmt.Ssequence 2
    let body ← peel tag[1]! ``CC.Stmt.Ssequence 2
    let choose ← peel body[0]! ``CC.Stmt.Sifthenelse 3
    let main ← peel next[1]! ``CC.Cont.Kloop1 3
    Lean.Elab.Tactic.closeMainGoal `actual_byte_fault_exit_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[choose[1]!,body[1]!,main[0]!,copy[0]!,loop[0]!,next[0]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_byte_fault_exit_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def data : CC.Stmt := by run_tac cache (← `(parts.data))
private noncomputable def after : CC.Stmt := by run_tac cache (← `(parts.after))
private noncomputable def mainBody : CC.Stmt := by run_tac cache (← `(parts.mainBody))
private noncomputable def copyFault : CC.Stmt := by run_tac cache (← `(parts.copyFault))
private noncomputable def faultBody : CC.Stmt := by run_tac cache (← `(parts.faultBody))
private noncomputable def mainTail : CC.Stmt := by run_tac cache (← `(parts.mainTail))
noncomputable def continuation (k : CC.Cont) : CC.Cont :=
  .Kseq after (.Kloop1 mainBody .Sbreak (Arm64CiliumCallerConfigByteSecondWidth.continuation k))
noncomputable def resultEnv (le : CC.TempEnv) (cell word target : CC.Block) : CC.TempEnv :=
  let a := (Arm64CiliumCallerConfigByteSecondInput.resultEnv le cell word target).set ___a64_load_fault__1 (CC.Val.Vint 0)
  let b := a.set ___a64_load_value__1 (CC.Val.Vlong 0)
  let c := b.set ___a64_load_preserve__1 (CC.Val.Vlong 0)
  c.set ___a64_load_tag__1 (CC.Val.Vint 0)

private theorem continuation_source (k : CC.Cont) :
    Arm64CiliumCallerConfigByteSecondTag.checkContinuation k =
      .Kseq copyFault (.Kloop1 faultBody .Sbreak (.Kseq mainTail
        (.Kloop1 mainBody .Sbreak (Arm64CiliumCallerConfigByteSecondWidth.continuation k)))) := rfl
private theorem tail_source : mainTail =
    .Ssequence (.Sset ___a64_load_value__1 (.Ecast (.Econst_int (CC.Integers.Int.repr 0) CC.tint) CC.tulong))
      (.Ssequence (.Sset ___a64_load_preserve__1 (.Ecast (.Econst_int (CC.Integers.Int.repr 0) CC.tint) CC.tulong))
        (.Ssequence (.Sset ___a64_load_tag__1 (.Ecast (.Econst_int (CC.Integers.Int.repr 0) CC.tuint) CC.tuchar))
          (.Ssequence (.Sifthenelse (.Eunop .Onotbool (.Etempvar ___a64_load_fault__1 CC.tint) CC.tint)
            data .Sskip) after))) := rfl
private theorem copy_source : copyFault =
    .Sset ___a64_load_fault__1 (.Etempvar ___a64_fault_result__2 CC.tint) := rfl

private theorem bools (memory : CC.Mem) :
    CC.Cop.boolVal (CC.Val.Vint 0) CC.tint memory = some false ∧
    CC.Cop.boolVal (CC.Val.Vint 1) CC.tint memory = some true := ⟨rfl,rfl⟩

private theorem guard_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_load_fault__1 = some (CC.Val.Vint 0)) :
    CC.doEvalExpr ge e le memory
      (.Eunop .Onotbool (.Etempvar ___a64_load_fault__1 CC.tint) CC.tint) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]
  rfl

private theorem bool_int (memory : CC.Mem) :
    CC.Cop.boolVal (CC.Val.Vint 0) CC.tint memory = some false ∧
    CC.Cop.boolVal (CC.Val.Vint 1) CC.tint memory = some true := ⟨rfl,rfl⟩

private theorem sequence_next (f : CC.Function) (a b : CC.Stmt) (k : CC.Cont)
    (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State f (.Ssequence a b) k e le memory)
      (.State f a (.Kseq b k) e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

private theorem skip_next (f : CC.Function) (statement : CC.Stmt) (k : CC.Cont)
    (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State f .Sskip (.Kseq statement k) e le memory)
      (.State f statement k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

private theorem copy_value (e : CC.Env) (le : CC.TempEnv) (cell word target : CC.Block)
    (memory : CC.Mem) :
    CC.doEvalExpr ge e (Arm64CiliumCallerConfigByteSecondInput.resultEnv le cell word target) memory
      (.Etempvar ___a64_fault_result__2 CC.tint) = some (CC.Val.Vint 0) := by
  simp only [CC.doEvalExpr,Arm64CiliumCallerConfigByteSecondInput.resultEnv,CC.PTree.gss]

private theorem choose_value (le : CC.TempEnv) (cell word target : CC.Block) :
    (resultEnv le cell word target).get ___a64_load_fault__1 = some (CC.Val.Vint 0) := by
  unfold resultEnv
  rw [CC.PTree.gso _ _ _ _ (by decide +kernel : ___a64_load_tag__1 ≠ ___a64_load_fault__1),
    CC.PTree.gso _ _ _ _ (by decide +kernel : ___a64_load_preserve__1 ≠ ___a64_load_fault__1),
    CC.PTree.gso _ _ _ _ (by decide +kernel : ___a64_load_value__1 ≠ ___a64_load_fault__1)]
  exact CC.PTree.gss _ _ _

/-- The reached pointer path initializes the second load on the same memory. -/
private theorem reach (e : CC.Env) (le : CC.TempEnv) (cell word target : CC.Block) (k : CC.Cont)
    (memory : CC.Mem) :
    InternalRun ge 15
      (.State procedure .Sskip (Arm64CiliumCallerConfigByteSecondTag.checkContinuation k) e
        (Arm64CiliumCallerConfigByteSecondInput.resultEnv le cell word target) memory)
      (.State procedure (.Sifthenelse
        (.Eunop .Onotbool (.Etempvar ___a64_load_fault__1 CC.tint) CC.tint) data .Sskip)
        (continuation k) e (resultEnv le cell word target) memory) := by
  run_tac do
    for _ in [:15] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic|
        simp only [continuation_source,copy_source,tail_source,
          CC.doStep,guard_value,CC.doEvalExpr,CC.typeof,Arm64CiliumCallerConfigByteSecondInput.resultEnv,
          CC.PTree.gss,CC.PTree.gso,ite_true,ite_false,Bool.false_eq_true,
          (bools $(Lean.mkIdent `memory)).1,(bools $(Lean.mkIdent `memory)).2] <;> rfl))
  exact .refl _

/-- Copy the resolved pointer's fault flag, initialize the load temporaries,
and enter the actual guarded second-byte data body on the same memory. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (cell word target : CC.Block) (k : CC.Cont)
    (memory : CC.Mem) :
    InternalRun ge 16
      (.State procedure .Sskip (Arm64CiliumCallerConfigByteSecondTag.checkContinuation k) e
        (Arm64CiliumCallerConfigByteSecondInput.resultEnv le cell word target) memory)
      (.State procedure data (continuation k) e (resultEnv le cell word target) memory) := by
  refine (reach e le cell word target k memory).trans (m := 1) ?_
  refine InternalRun.step trivial ?_ (.refl _)
  apply CC.Step.ifthenelse (v1 := CC.Val.Vint 1) (b := true)
  · exact CC.doEvalExpr_sound _ _ _ _ _ _
      (guard_value e _ memory (choose_value le cell word target))
  · rfl

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondExit
