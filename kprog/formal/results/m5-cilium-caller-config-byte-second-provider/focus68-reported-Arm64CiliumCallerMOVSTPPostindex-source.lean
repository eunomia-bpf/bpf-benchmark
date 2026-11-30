import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterSuffix19

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPPostindex
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  body : CC.Stmt
  condition : CC.Expr
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "original STP postindex expected {ctor}"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPSecondOffset.postindex)) none
    let loop ← peel original ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let setup ← peel body[0]! ``CC.Stmt.Ssequence 2
    let choose ← peel setup[0]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_stp_postindex
      (← Lean.Meta.mkAppM ``Parts.mk #[loop[0]!,choose[0]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_stp_postindex_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def stage : CC.Stmt := Arm64CiliumCallerMOVSTPSecondOffset.postindex
private noncomputable def body : CC.Stmt := by run_tac cache (← `(parts.body))
private noncomputable def condition : CC.Expr := by run_tac cache (← `(parts.condition))

theorem source : stage = .Sloop body .Sbreak := rfl
theorem body_source : body = .Ssequence
    (.Ssequence (.Sifthenelse condition s_trusted_arm64_arm64_sim_xdp_580 s_trusted_arm64_arm64_sim_xdp_581)
      (.Sset ___a64_l_pp__3 (.Ecast (.Etempvar _t'595 CC.tulong) CC.tlong)))
    (.Sifthenelse (.Ebinop .One (.Etempvar ___a64_l_pp__3 CC.tlong)
      (.Econst_int (0#32) CC.tint) CC.tint) s_trusted_arm64_arm64_sim_xdp_582 .Sskip) := rfl
private theorem zero_source : s_trusted_arm64_arm64_sim_xdp_581 =
    .Sset _t'595 (.Ecast (.Econst_int (0#32) CC.tint) CC.tulong) := rfl
private theorem condition_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory condition = some (.Vint (0#32)) := rfl
private theorem condition_type : CC.typeof condition = CC.tuint := rfl
private theorem zero_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (0#32) CC.tint) CC.tulong) = some (.Vlong (0#64)) := rfl
private theorem pp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get _t'595 = some (.Vlong (0#64))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar _t'595 CC.tulong) CC.tlong) = some (.Vlong (0#64)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem nonzero_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_pp__3 = some (.Vlong (0#64))) :
    CC.doEvalExpr ge e le memory (.Ebinop .One (.Etempvar ___a64_l_pp__3 CC.tlong)
      (.Econst_int (0#32) CC.tint) CC.tint) = some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem compare_type (a b : CC.Expr) : CC.typeof (.Ebinop .One a b CC.tint) = CC.tint := rfl
private theorem bools (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false ∧
    CC.Cop.boolVal (.Vint (0#32)) CC.tuint memory = some false := ⟨rfl,rfl⟩

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  CC.PTree.set ___a64_l_pp__3 (CC.Val.Vlong (0#64)) (CC.PTree.set _t'595 (CC.Val.Vlong (0#64)) le)

/-- The original encoded postindex bit is zero. Its complete pointer-writer
alternative remains original; eleven actual steps preserve the whole heap. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 11 (.State procedure stage k e le memory)
      (.State procedure .Sskip k e (resultEnv le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp only [source,body_source,zero_source,steps,InternalPath,InternalState,CC.doStep,
      condition_value,condition_type,zero_value,pp_value,nonzero_value,compare_type,(bools memory).1,(bools memory).2,
      CC.PTree.gss,resultEnv,ite_true,ite_false,Bool.false_eq_true,true_and,and_true,CC.E0,CC.Eapp,List.nil_append] <;> trivial

theorem temp_frame (le : CC.TempEnv) (id : CC.Ident) (a : id ≠ _t'595) (b : id ≠ ___a64_l_pp__3) :
    (resultEnv le).get id = le.get id := by
  unfold resultEnv
  rw [CC.PTree.gso ___a64_l_pp__3 id _ _ (Ne.symm b),CC.PTree.gso _t'595 id _ _ (Ne.symm a)]

theorem values (le : CC.TempEnv) :
    (resultEnv le).get _t'595 = some (.Vlong (0#64)) ∧
    (resultEnv le).get ___a64_l_pp__3 = some (.Vlong (0#64)) := by
  constructor
  · unfold resultEnv
    rw [CC.PTree.gso ___a64_l_pp__3 _t'595 _ _ (by decide +kernel),CC.PTree.gss]
  · exact CC.PTree.gss _ _ _

/-- Exit the actual second578/579 loop and execute its original postindex
loop, with exactly the original caller continuation and unchanged whole heap. -/
theorem from_store (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 14
      (.State procedure .Sskip (Arm64CiliumCallerMOVSTPSecondOffset.continuation k) e le memory)
      (.State procedure .Sskip k e (resultEnv le) memory) := by
  have enter : InternalRun ge 3
      (.State procedure .Sskip (Arm64CiliumCallerMOVSTPSecondOffset.continuation k) e le memory)
      (.State procedure stage k e le memory) := by
    unfold Arm64CiliumCallerMOVSTPSecondOffset.continuation
    rw [Arm64CiliumCallerMOVSTPSecondOffset.second_break_source]
    refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
    refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  exact enter.trans (execute e le memory k)

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPPostindex
