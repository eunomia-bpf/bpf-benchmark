import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZCall

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZSelect
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigByteCBZTest (answer)
private structure Parts where
  guard : CC.Stmt
  zero : CC.Stmt
  choice : CC.Stmt
  cold : CC.Stmt
  decision : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "original CBZ conditional dispatch changed"
      pure node.getAppArgs
    let source ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteCBZCall.tail)) none
    let pair ← peel source ``CC.Stmt.Ssequence 2
    let guard ← peel pair[0]! ``CC.Stmt.Sifthenelse 3
    let choice ← peel pair[1]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_cbz_dispatch_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[pair[0]!,guard[2]!,pair[1]!,choice[1]!,choice[2]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_cbz_dispatch_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def guard : CC.Stmt := by run_tac cache (← `(parts.guard))
private noncomputable def zero : CC.Stmt := by run_tac cache (← `(parts.zero))
private noncomputable def choice : CC.Stmt := by run_tac cache (← `(parts.choice))
private noncomputable def cold : CC.Stmt := by run_tac cache (← `(parts.cold))
private noncomputable def decision : CC.Stmt := by run_tac cache (← `(parts.decision))
noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv := le.set _t'743 (.Vint (0#32))
private noncomputable def constantGuard : CC.Expr := .Ebinop .Ole
  (.Econst_int (CC.Integers.Int.repr 96) CC.tint) (.Econst_int (CC.Integers.Int.repr 24) CC.tint) CC.tint
private noncomputable def castFlag : CC.Expr := .Ecast (.Etempvar _t'743 CC.tint) CC.tuchar

theorem source : Arm64CiliumCallerConfigByteCBZCall.tail = .Ssequence guard choice ∧
    guard = .Sifthenelse constantGuard (.Sset _t'743
      (.Ecast (.Econst_int (CC.Integers.Int.repr 1) CC.tint) CC.tint)) zero ∧
    zero = .Sset _t'743 (.Ecast (.Econst_int (CC.Integers.Int.repr 0) CC.tint) CC.tint) ∧
    choice = .Sifthenelse castFlag cold decision ∧
    decision = .Sifthenelse (.Etempvar ___a64_l_taken CC.tint) (.Sgoto _arm64_l_60) .Sskip := ⟨rfl,rfl,rfl,rfl,rfl⟩
private theorem guard_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory constantGuard = some (.Vint (0#32)) := rfl
private theorem flag_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e (resultEnv le) memory castFlag = some (.Vint (0#32)) := by
  simp only [resultEnv,castFlag,CC.doEvalExpr,CC.PTree.gss]; rfl

private theorem first (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 5 (.State procedure Arm64CiliumCallerConfigByteCBZCall.tail k e le memory)
      (.State procedure decision k e (resultEnv le) memory) := by
  rw [source.1]
  refine .step (mid := .State procedure guard (.Kseq choice k) e le memory) trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step (mid := .State procedure zero (.Kseq choice k) e le memory) trivial ?_ ?_
  · rw [source.2.1]
    apply CC.doStep_sound
    simp only [CC.doStep,guard_value,CC.typeof,constantGuard,CC.Cop.boolVal,CC.Cop.classifyBool,CC.tint]
    rfl
  refine .step (mid := .State procedure .Sskip (.Kseq choice k) e (resultEnv le) memory) trivial ?_ ?_
  · rw [source.2.2.1]
    exact CC.doStep_sound _ _ _ _ rfl
  refine .step (mid := .State procedure choice k e (resultEnv le) memory) trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial ?_ (.refl _)
  rw [source.2.2.2.1]
  apply CC.doStep_sound
  simp only [CC.doStep,flag_value,CC.typeof,castFlag,CC.Cop.boolVal,CC.Cop.classifyBool,CC.tuchar]
  rfl

/-- The ORIGINAL 96<=24 flag is false, so the ORIGINAL final conditional uses
the actual helper return. Zero selects goto60; nonzero leaves the loop by skip.
Both outcomes retain the SAME heap and all other live temporary values. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (byte : BitVec 8)
    (read : le.get ___a64_l_taken = some (.Vint (answer byte))) :
    InternalRun ge 6 (.State procedure Arm64CiliumCallerConfigByteCBZCall.tail k e le memory)
      (.State procedure (if byte = 0#8 then .Sgoto _arm64_l_60 else .Sskip) k e (resultEnv le) memory) := by
  have kept : (resultEnv le).get ___a64_l_taken = some (.Vint (answer byte)) :=
    (CC.PTree.gso _ _ _ _ (by decide +kernel : _t'743 ≠ ___a64_l_taken)).trans read
  have selected : InternalRun ge 1 (.State procedure decision k e (resultEnv le) memory)
      (.State procedure (if byte = 0#8 then .Sgoto _arm64_l_60 else .Sskip) k e (resultEnv le) memory) := by
    by_cases yes : byte = 0#8
    all_goals
      apply InternalRun.step
      · trivial
      · rw [source.2.2.2.2]
        apply CC.doStep_sound
        simp only [CC.doStep,CC.doEvalExpr,kept,answer,yes,ite_true,ite_false,CC.typeof,
          CC.Cop.boolVal,CC.Cop.classifyBool,CC.tint]
        rfl
      · exact .refl _
  exact (first e le memory k).trans selected

theorem frame (le : CC.TempEnv) (id : CC.Ident) (other : id ≠ _t'743) :
    (resultEnv le).get id = le.get id := CC.PTree.gso _ _ _ _ other.symm

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZSelect
