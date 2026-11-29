import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPPrefix

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPGuards
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  first : CC.Stmt
  guard20 : CC.Stmt
  guard19 : CC.Stmt
  fault : CC.Stmt
  after : CC.Stmt
  condition : CC.Expr
  cold20 : CC.Stmt
  cold19 : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual STP guards changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPPrefix.guards)) none
    let one ← peel original ``CC.Stmt.Ssequence 2
    let two ← peel one[1]! ``CC.Stmt.Ssequence 2
    let three ← peel two[1]! ``CC.Stmt.Ssequence 2
    let four ← peel three[1]! ``CC.Stmt.Ssequence 2
    let fault ← peel four[0]! ``CC.Stmt.Sifthenelse 3
    let body20 ← peel (← peel two[0]! ``CC.Stmt.Sloop 2)[0]! ``CC.Stmt.Ssequence 2
    let choice20 ← peel body20[0]! ``CC.Stmt.Ssequence 2
    let condition ← peel choice20[0]! ``CC.Stmt.Sifthenelse 3
    let cold20 ← peel choice20[1]! ``CC.Stmt.Sifthenelse 3
    let body19 ← peel (← peel three[0]! ``CC.Stmt.Sloop 2)[0]! ``CC.Stmt.Ssequence 2
    let choice19 ← peel body19[0]! ``CC.Stmt.Ssequence 2
    let cold19 ← peel choice19[1]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_stp_guards
      (← Lean.Meta.mkAppM ``Parts.mk #[one[0]!,two[0]!,three[0]!,fault[1]!,four[1]!,condition[0]!,cold20[1]!,cold19[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_stp_guard_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def first : CC.Stmt := by run_tac cache (← `(parts.first))
private noncomputable def guard20 : CC.Stmt := by run_tac cache (← `(parts.guard20))
private noncomputable def guard19 : CC.Stmt := by run_tac cache (← `(parts.guard19))
private noncomputable def fault : CC.Stmt := by run_tac cache (← `(parts.fault))
noncomputable def after : CC.Stmt := by run_tac cache (← `(parts.after))
private noncomputable def condition : CC.Expr := by run_tac cache (← `(parts.condition))
private noncomputable def cold20 : CC.Stmt := by run_tac cache (← `(parts.cold20))
private noncomputable def cold19 : CC.Stmt := by run_tac cache (← `(parts.cold19))
private noncomputable def unsupported : CC.Stmt := .Sloop
  (.Scall none (.Evar _arm64_sim_unsupported_opcode (.Tfunction [] CC.tvoid CC.cc_default)) []) .Sbreak

theorem source : Arm64CiliumCallerMOVSTPPrefix.guards = .Ssequence first
    (.Ssequence guard20 (.Ssequence guard19
      (.Ssequence (.Sifthenelse (.Etempvar ___a64_pm_load CC.tint) fault .Sskip) after))) := rfl
private theorem first_source : first = .Ssequence
    (.Sifthenelse (.Etempvar ___a64_pm_load CC.tint)
      (.Sset _t'215 (.Ecast (.Ebinop .Oeq (.Econst_int (255#32) CC.tuint)
        (.Econst_int (20#32) CC.tuint) CC.tint) CC.tbool))
      (.Sset _t'215 (.Econst_int (0#32) CC.tint)))
    (.Sifthenelse (.Etempvar _t'215 CC.tint) unsupported .Sskip) := rfl
private theorem guard20_source : guard20 = .Sloop
    (.Ssequence (.Ssequence
      (.Sifthenelse condition
        (.Sset _t'216 (.Ecast (.Ebinop .One (.Econst_int (32#32) CC.tuint)
          (.Econst_int (32#32) CC.tuint) CC.tint) CC.tbool))
        (.Sset _t'216 (.Econst_int (0#32) CC.tint)))
      (.Sifthenelse (.Etempvar _t'216 CC.tint) cold20 (.Sset _t'217 (.Econst_int (0#32) CC.tint))))
      (.Sifthenelse (.Etempvar _t'217 CC.tint) unsupported .Sskip)) .Sbreak := rfl
private theorem guard19_source : guard19 = .Sloop
    (.Ssequence (.Ssequence
      (.Sifthenelse condition
        (.Sset _t'219 (.Ecast (.Ebinop .One (.Econst_int (32#32) CC.tuint)
          (.Econst_int (32#32) CC.tuint) CC.tint) CC.tbool))
        (.Sset _t'219 (.Econst_int (0#32) CC.tint)))
      (.Sifthenelse (.Etempvar _t'219 CC.tint) cold19 (.Sset _t'220 (.Econst_int (0#32) CC.tint))))
      (.Sifthenelse (.Etempvar _t'220 CC.tint) unsupported .Sskip)) .Sbreak := rfl
private theorem condition_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory condition = some (.Vint (0#32)) := rfl
private theorem condition_type : CC.typeof condition = CC.tuint := rfl
private theorem temp_type (id : CC.Ident) (ty : CC.Ty) : CC.typeof (.Etempvar id ty) = ty := rfl
private theorem literal_type : CC.typeof (.Econst_int (0#32) CC.tint) = CC.tint := rfl
private theorem temp_eval (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (id : CC.Ident) (ty : CC.Ty) : CC.doEvalExpr ge e le memory (.Etempvar id ty) = le.get id := rfl
private theorem zero_eval (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Econst_int (0#32) CC.tint) = some (.Vint (0#32)) := rfl
private theorem bool_zero (ty : CC.Ty) (memory : CC.Mem)
    (kind : ty = CC.tint ∨ ty = CC.tuint) : CC.Cop.boolVal (.Vint (0#32)) ty memory = some false := by
  rcases kind with rfl | rfl <;> rfl

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  let a := le.set _t'215 (CC.Val.Vint (0#32))
  let b := a.set _t'216 (CC.Val.Vint (0#32))
  let c := b.set _t'217 (CC.Val.Vint (0#32))
  let d := c.set _t'219 (CC.Val.Vint (0#32))
  d.set _t'220 (CC.Val.Vint (0#32))

/-- Actual store mode and encoded no-pre/post flags bypass only the original
unsupported/load-fault branches. All cold branches and the whole heap remain. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (load : le.get ___a64_pm_load = some (.Vint (0#32))) :
    InternalRun ge 38 (.State procedure Arm64CiliumCallerMOVSTPPrefix.guards k e le memory)
      (.State procedure after k e (resultEnv le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp +decide only [source,first_source,guard20_source,guard19_source,resultEnv,
      steps,InternalPath,InternalState,CC.doStep,condition_value,condition_type,temp_eval,
      temp_type,literal_type,zero_eval,bool_zero,CC.PTree.gss,CC.PTree.gso,load,
      ite_true,ite_false,Bool.false_eq_true,true_and,and_true,CC.E0,CC.Eapp,List.nil_append]

/-- Compose with the SAME current original label4 width/dispatch execution. -/
theorem from_first_str {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 81
      (.State procedure Arm64CiliumCallerWidthPrefix.rest k (Arm64CiliumCallerLink.allocation m).1 le memory)
      (.State procedure after (Arm64CiliumCallerMOVSTPPrefix.guardCont k)
        (Arm64CiliumCallerLink.allocation m).1
        (resultEnv (Arm64CiliumCallerMOVSTPPrefix.dispatchEnv (Arm64CiliumCallerMOVSTPPrefix.widthEnv le))) memory) :=
  (Arm64CiliumCallerMOVSTPPrefix.execute le k).trans
    (execute (Arm64CiliumCallerLink.allocation m).1
      (Arm64CiliumCallerMOVSTPPrefix.dispatchEnv (Arm64CiliumCallerMOVSTPPrefix.widthEnv le)) memory
      (Arm64CiliumCallerMOVSTPPrefix.guardCont k)
      (Arm64CiliumCallerMOVSTPPrefix.values _).2.2.1)

/-- The exact source temp updates retain every dispatch value and caller input. -/
theorem temp_frame (le : CC.TempEnv) (id : CC.Ident)
    (a : _t'215 ≠ id) (b : _t'216 ≠ id) (c : _t'217 ≠ id)
    (d : _t'219 ≠ id) (e : _t'220 ≠ id) :
    (resultEnv le).get id = le.get id := by
  unfold resultEnv
  rw [CC.PTree.gso _t'220 id _ _ e,CC.PTree.gso _t'219 id _ _ d,
    CC.PTree.gso _t'217 id _ _ c,CC.PTree.gso _t'216 id _ _ b,CC.PTree.gso _t'215 id _ _ a]

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPGuards
