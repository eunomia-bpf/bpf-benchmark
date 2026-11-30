import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPMemOffset

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPMemOffsetNumeric
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  body : CC.Stmt
  finish : CC.Stmt
  condition : CC.Expr
  zero : CC.Expr
  after : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual STP numeric offset changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPMemOffset.afterIndex)) none
    let outer ← peel original ``CC.Stmt.Ssequence 2
    let loop ← peel outer[0]! ``CC.Stmt.Sloop 2
    let a ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let b ← peel a[1]! ``CC.Stmt.Ssequence 2
    let c ← peel b[1]! ``CC.Stmt.Ssequence 2
    let pp ← peel c[0]! ``CC.Stmt.Ssequence 2
    let pair ← peel pp[0]! ``CC.Stmt.Ssequence 2
    let choose ← peel pair[0]! ``CC.Stmt.Sifthenelse 3
    let zero ← peel choose[2]! ``CC.Stmt.Sset 2
    let rest ← peel (← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPMemOffset.rest)) none) ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_stp_numeric
      (← Lean.Meta.mkAppM ``Parts.mk #[loop[0]!,outer[1]!,choose[0]!,zero[1]!,rest[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_stp_numeric_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def body : CC.Stmt := by run_tac cache (← `(parts.body))
private noncomputable def finish : CC.Stmt := by run_tac cache (← `(parts.finish))
private noncomputable def condition : CC.Expr := by run_tac cache (← `(parts.condition))
private noncomputable def zero : CC.Expr := by run_tac cache (← `(parts.zero))
noncomputable def after : CC.Stmt := by run_tac cache (← `(parts.after))

theorem source : Arm64CiliumCallerMOVSTPMemOffset.afterIndex =
    .Ssequence (.Sloop body .Sbreak) finish := rfl
private theorem body_source : body =
    .Ssequence (.Sset ___kprog_a64_mbo_imm__8 (.Etempvar ___a64_mbo_imm__8 CC.tulong))
    (.Ssequence (.Sset ___kprog_a64_mbo_index__8 (.Etempvar ___a64_mbo_index__8 CC.tulong))
      (.Ssequence
        (.Ssequence (.Ssequence
          (.Sifthenelse condition (.Sset _t'465 (.Econst_int (1#32) CC.tint)) (.Sset _t'465 zero))
          (.Sifthenelse (.Etempvar _t'465 CC.tint)
            (.Sset _t'466 (.Ecast (.Econst_int (1#32) CC.tint) CC.tint))
            (.Sset _t'466 (.Ecast (.Econst_int (0#32) CC.tint) CC.tint))))
          (.Sset ___kprog_a64_mbo_prepost__8 (.Etempvar _t'466 CC.tint)))
        (.Ssequence
          (.Ssequence (.Sifthenelse (.Etempvar ___a64_mbo_has_index__8 CC.tuchar)
            (.Sset _t'467 (.Ecast (.Econst_int (1#32) CC.tint) CC.tint))
            (.Sset _t'467 (.Ecast (.Econst_int (0#32) CC.tint) CC.tint)))
            (.Sset ___kprog_a64_mbo_has_index__8 (.Etempvar _t'467 CC.tint)))
          (.Ssequence
            (.Ssequence (.Sifthenelse (.Etempvar ___kprog_a64_mbo_prepost__8 CC.tint)
              s_trusted_arm64_arm64_sim_xdp_370 s_trusted_arm64_arm64_sim_xdp_371)
              (.Sset ___kprog_a64_mbo_base__8 (.Etempvar _t'468 CC.tulong)))
            (.Ssequence (.Sset ___kprog_a64_mbo_result__8 (.Etempvar ___kprog_a64_mbo_base__8 CC.tulong))
              (.Ssequence (.Sifthenelse (.Etempvar ___kprog_a64_mbo_has_index__8 CC.tint)
                s_trusted_arm64_arm64_sim_xdp_372 .Sskip)
                (.Sset ___a64_mbo_result__8 (.Etempvar ___kprog_a64_mbo_result__8 CC.tulong)))))))) := rfl
private theorem finish_source : finish =
    .Sset ___a64_mwg_off (.Ecast (.Etempvar ___a64_mbo_result__8 CC.tulong) CC.tlong) := rfl
private theorem rest_source : Arm64CiliumCallerMOVSTPMemOffset.rest = .Ssequence
    (.Sset ___a64_mwg_off (.Ebinop .Oadd (.Etempvar ___a64_mwg_off CC.tlong)
      (.Econst_int (0#32) CC.tint) CC.tlong)) after := rfl

private theorem flag (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory condition = some (.Vint (0#32)) := rfl
private theorem zero_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory zero = some (.Vint (0#32)) := rfl
private theorem condition_type : CC.typeof condition = CC.tuint := rfl
private theorem zero_type : CC.typeof zero = CC.tbool := rfl
private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (id : CC.Ident) (ty : CC.Ty) : CC.doEvalExpr ge e le memory (.Etempvar id ty) = le.get id := rfl
private theorem zero_int (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (0#32) CC.tint) CC.tint) = some (.Vint (0#32)) := rfl
private theorem cast16 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (ty : CC.Ty) (read : le.get id = some (.Vlong (16#64))) (kind : ty = CC.tulong ∨ ty = CC.tlong) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id CC.tulong) ty) = some (.Vlong (16#64)) := by
  rcases kind with rfl | rfl <;> simp only [CC.doEvalExpr,read] <;> rfl
private theorem bool_zero (ty : CC.Ty) (memory : CC.Mem)
    (kind : ty = CC.tint ∨ ty = CC.tuint ∨ ty = CC.tuchar) :
    CC.Cop.boolVal (.Vint (0#32)) ty memory = some false := by
  rcases kind with rfl | rfl | rfl <;> rfl
private theorem plus_zero (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_mwg_off = some (.Vlong (16#64))) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oadd (.Etempvar ___a64_mwg_off CC.tlong)
      (.Econst_int (0#32) CC.tint) CC.tlong) = some (.Vlong (16#64)) := by
  simp only [CC.doEvalExpr,read]
  rfl

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  let a := (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le).set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64))
  let b := a.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64))
  let c := b.set _t'465 (CC.Val.Vint (0#32))
  let d := c.set _t'466 (CC.Val.Vint (0#32))
  let e := d.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32))
  let f := e.set _t'467 (CC.Val.Vint (0#32))
  let g := f.set ___kprog_a64_mbo_has_index__8 (CC.Val.Vint (0#32))
  let h := g.set _t'468 (CC.Val.Vlong (16#64))
  let i := h.set ___kprog_a64_mbo_base__8 (CC.Val.Vlong (16#64))
  let j := i.set ___kprog_a64_mbo_result__8 (CC.Val.Vlong (16#64))
  let k := j.set ___a64_mbo_result__8 (CC.Val.Vlong (16#64))
  k.set ___a64_mwg_off (CC.Val.Vlong (16#64))
noncomputable def finalEnv (le : CC.TempEnv) : CC.TempEnv :=
  (resultEnv le).set ___a64_mwg_off (.Vlong (16#64))

private theorem flat_read0 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le) memory (.Etempvar ___a64_mbo_imm__8 CC.tulong) = some (CC.Val.Vlong (16#64)) := by
  have lookup : (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le).get ___a64_mbo_imm__8 = some (CC.Val.Vlong (16#64)) := by
    unfold Arm64CiliumCallerMOVSTPMemOffset.resultEnv
    rw [CC.PTree.gso ___a64_mbo_index__8 ___a64_mbo_imm__8 _ _ (by decide +kernel), CC.PTree.gss]
  simp only [CC.doEvalExpr,lookup]

private theorem flat_read1 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le)) memory (.Etempvar ___a64_mbo_index__8 CC.tulong) = some (CC.Val.Vlong (0#64)) := by
  have lookup : (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le)).get ___a64_mbo_index__8 = some (CC.Val.Vlong (0#64)) := by
    unfold Arm64CiliumCallerMOVSTPMemOffset.resultEnv
    rw [CC.PTree.gso ___kprog_a64_mbo_imm__8 ___a64_mbo_index__8 _ _ (by decide +kernel), CC.PTree.gss]
  simp only [CC.doEvalExpr,lookup]

private theorem flat_read2 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le)))) memory (.Etempvar _t'465 CC.tint) = some (CC.Val.Vint (0#32)) := by
  have lookup : (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le)))).get _t'465 = some (CC.Val.Vint (0#32)) := by
    unfold Arm64CiliumCallerMOVSTPMemOffset.resultEnv
    rw [CC.PTree.gss]
  simp only [CC.doEvalExpr,lookup]

private theorem flat_read3 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le))))) memory (.Etempvar _t'466 CC.tint) = some (CC.Val.Vint (0#32)) := by
  have lookup : (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le))))).get _t'466 = some (CC.Val.Vint (0#32)) := by
    unfold Arm64CiliumCallerMOVSTPMemOffset.resultEnv
    rw [CC.PTree.gss]
  simp only [CC.doEvalExpr,lookup]

private theorem flat_read4 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le)))))) memory (.Etempvar ___a64_mbo_has_index__8 CC.tuchar) = some (CC.Val.Vint (0#32)) := by
  have lookup : (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le)))))).get ___a64_mbo_has_index__8 = some (CC.Val.Vint (0#32)) := by
    unfold Arm64CiliumCallerMOVSTPMemOffset.resultEnv
    rw [CC.PTree.gso ___kprog_a64_mbo_prepost__8 ___a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gso _t'466 ___a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gso _t'465 ___a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gso ___kprog_a64_mbo_index__8 ___a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gso ___kprog_a64_mbo_imm__8 ___a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gso ___a64_mbo_index__8 ___a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gso ___a64_mbo_imm__8 ___a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gso ___a64_mbo_isrc__8 ___a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gso _t'456 ___a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gss]
  simp only [CC.doEvalExpr,lookup]

private theorem flat_read5 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e (CC.PTree.set _t'467 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le))))))) memory (.Etempvar _t'467 CC.tint) = some (CC.Val.Vint (0#32)) := by
  have lookup : (CC.PTree.set _t'467 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le))))))).get _t'467 = some (CC.Val.Vint (0#32)) := by
    unfold Arm64CiliumCallerMOVSTPMemOffset.resultEnv
    rw [CC.PTree.gss]
  simp only [CC.doEvalExpr,lookup]

private theorem flat_read6 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e (CC.PTree.set ___kprog_a64_mbo_has_index__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'467 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le)))))))) memory (.Etempvar ___kprog_a64_mbo_prepost__8 CC.tint) = some (CC.Val.Vint (0#32)) := by
  have lookup : (CC.PTree.set ___kprog_a64_mbo_has_index__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'467 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le)))))))).get ___kprog_a64_mbo_prepost__8 = some (CC.Val.Vint (0#32)) := by
    unfold Arm64CiliumCallerMOVSTPMemOffset.resultEnv
    rw [CC.PTree.gso ___kprog_a64_mbo_has_index__8 ___kprog_a64_mbo_prepost__8 _ _ (by decide +kernel), CC.PTree.gso _t'467 ___kprog_a64_mbo_prepost__8 _ _ (by decide +kernel), CC.PTree.gss]
  simp only [CC.doEvalExpr,lookup]

private theorem flat_read7 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e (CC.PTree.set _t'468 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_has_index__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'467 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le))))))))) memory (.Etempvar _t'468 CC.tulong) = some (CC.Val.Vlong (16#64)) := by
  have lookup : (CC.PTree.set _t'468 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_has_index__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'467 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le))))))))).get _t'468 = some (CC.Val.Vlong (16#64)) := by
    unfold Arm64CiliumCallerMOVSTPMemOffset.resultEnv
    rw [CC.PTree.gss]
  simp only [CC.doEvalExpr,lookup]

private theorem flat_read8 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e (CC.PTree.set ___kprog_a64_mbo_base__8 (CC.Val.Vlong (16#64)) (CC.PTree.set _t'468 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_has_index__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'467 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le)))))))))) memory (.Etempvar ___kprog_a64_mbo_base__8 CC.tulong) = some (CC.Val.Vlong (16#64)) := by
  have lookup : (CC.PTree.set ___kprog_a64_mbo_base__8 (CC.Val.Vlong (16#64)) (CC.PTree.set _t'468 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_has_index__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'467 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le)))))))))).get ___kprog_a64_mbo_base__8 = some (CC.Val.Vlong (16#64)) := by
    unfold Arm64CiliumCallerMOVSTPMemOffset.resultEnv
    rw [CC.PTree.gss]
  simp only [CC.doEvalExpr,lookup]

private theorem flat_read9 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e (CC.PTree.set ___kprog_a64_mbo_result__8 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_base__8 (CC.Val.Vlong (16#64)) (CC.PTree.set _t'468 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_has_index__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'467 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le))))))))))) memory (.Etempvar ___kprog_a64_mbo_has_index__8 CC.tint) = some (CC.Val.Vint (0#32)) := by
  have lookup : (CC.PTree.set ___kprog_a64_mbo_result__8 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_base__8 (CC.Val.Vlong (16#64)) (CC.PTree.set _t'468 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_has_index__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'467 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le))))))))))).get ___kprog_a64_mbo_has_index__8 = some (CC.Val.Vint (0#32)) := by
    unfold Arm64CiliumCallerMOVSTPMemOffset.resultEnv
    rw [CC.PTree.gso ___kprog_a64_mbo_result__8 ___kprog_a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gso ___kprog_a64_mbo_base__8 ___kprog_a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gso _t'468 ___kprog_a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gss]
  simp only [CC.doEvalExpr,lookup]

private theorem flat_read10 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e (CC.PTree.set ___kprog_a64_mbo_result__8 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_base__8 (CC.Val.Vlong (16#64)) (CC.PTree.set _t'468 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_has_index__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'467 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le))))))))))) memory (.Etempvar ___kprog_a64_mbo_result__8 CC.tulong) = some (CC.Val.Vlong (16#64)) := by
  have lookup : (CC.PTree.set ___kprog_a64_mbo_result__8 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_base__8 (CC.Val.Vlong (16#64)) (CC.PTree.set _t'468 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_has_index__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'467 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le))))))))))).get ___kprog_a64_mbo_result__8 = some (CC.Val.Vlong (16#64)) := by
    unfold Arm64CiliumCallerMOVSTPMemOffset.resultEnv
    rw [CC.PTree.gss]
  simp only [CC.doEvalExpr,lookup]

private theorem flat_read11 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e (CC.PTree.set ___a64_mbo_result__8 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_result__8 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_base__8 (CC.Val.Vlong (16#64)) (CC.PTree.set _t'468 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_has_index__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'467 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le)))))))))))) memory (.Ecast (.Etempvar ___a64_mbo_result__8 CC.tulong) CC.tlong) = some (CC.Val.Vlong (16#64)) := by
  have lookup : (CC.PTree.set ___a64_mbo_result__8 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_result__8 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_base__8 (CC.Val.Vlong (16#64)) (CC.PTree.set _t'468 (CC.Val.Vlong (16#64)) (CC.PTree.set ___kprog_a64_mbo_has_index__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'467 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le)))))))))))).get ___a64_mbo_result__8 = some (CC.Val.Vlong (16#64)) := by
    unfold Arm64CiliumCallerMOVSTPMemOffset.resultEnv
    rw [CC.PTree.gss]
  simp only [CC.doEvalExpr,lookup]
  rfl

private theorem flat_read12 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e (CC.PTree.set ___kprog_a64_mbo_has_index__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'467 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le)))))))) memory (.Ecast (.Etempvar ___kprog_a64_mbo_imm__8 CC.tulong) CC.tulong) = some (CC.Val.Vlong (16#64)) := by
  have lookup : (CC.PTree.set ___kprog_a64_mbo_has_index__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'467 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_prepost__8 (CC.Val.Vint (0#32)) (CC.PTree.set _t'466 (CC.Val.Vint (0#32)) (CC.PTree.set _t'465 (CC.Val.Vint (0#32)) (CC.PTree.set ___kprog_a64_mbo_index__8 (CC.Val.Vlong (0#64)) (CC.PTree.set ___kprog_a64_mbo_imm__8 (CC.Val.Vlong (16#64)) (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le)))))))).get ___kprog_a64_mbo_imm__8 = some (CC.Val.Vlong (16#64)) := by
    unfold Arm64CiliumCallerMOVSTPMemOffset.resultEnv
    rw [CC.PTree.gso ___kprog_a64_mbo_has_index__8 ___kprog_a64_mbo_imm__8 _ _ (by decide +kernel), CC.PTree.gso _t'467 ___kprog_a64_mbo_imm__8 _ _ (by decide +kernel), CC.PTree.gso ___kprog_a64_mbo_prepost__8 ___kprog_a64_mbo_imm__8 _ _ (by decide +kernel), CC.PTree.gso _t'466 ___kprog_a64_mbo_imm__8 _ _ (by decide +kernel), CC.PTree.gso _t'465 ___kprog_a64_mbo_imm__8 _ _ (by decide +kernel), CC.PTree.gso ___kprog_a64_mbo_index__8 ___kprog_a64_mbo_imm__8 _ _ (by decide +kernel), CC.PTree.gss]
  simp only [CC.doEvalExpr,lookup]
  rfl

private theorem temp_type (id : CC.Ident) (ty : CC.Ty) : CC.typeof (.Etempvar id ty) = ty := rfl
private theorem bools (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false ∧
    CC.Cop.boolVal (.Vint (0#32)) CC.tuint memory = some false ∧
    CC.Cop.boolVal (.Vint (0#32)) CC.tuchar memory = some false := ⟨rfl,rfl,rfl⟩

/-- The ORIGINAL encoded pre/post flags are BOTH false, so the original
s371 cast-immediate path derives16 rather than firstSTR's zero offset. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 44
      (.State procedure Arm64CiliumCallerMOVSTPMemOffset.afterIndex k e
        (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le) memory)
      (.State procedure .Sskip k e (resultEnv le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp only [source,body_source,finish_source,s_trusted_arm64_arm64_sim_xdp_371,
      steps,InternalPath,InternalState,CC.doStep,condition_type,zero_type,temp_type,
      flag,zero_value,zero_int,flat_read0,flat_read1,flat_read2,flat_read3,flat_read4,flat_read5,flat_read6,flat_read7,flat_read8,flat_read9,flat_read10,flat_read11,flat_read12,
      (bools memory).1,(bools memory).2.1,(bools memory).2.2,resultEnv,
      ite_true,ite_false,Bool.false_eq_true,true_and,and_true,CC.E0,CC.Eapp,List.nil_append]


/-- Leave the original outer loop and execute its original offset-plus-zero
assignment. The next actual GPR20 reader sees16 on the SAME complete heap. -/
theorem advance (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 50
      (.State procedure Arm64CiliumCallerMOVSTPMemOffset.afterIndex
        (.Kloop1 Arm64CiliumCallerMOVSTPMemOffset.body .Sbreak
          (.Kseq Arm64CiliumCallerMOVSTPMemOffset.rest (Arm64CiliumCallerMOVSTPMemOffset.continuation k)))
        e (Arm64CiliumCallerMOVSTPMemOffset.resultEnv le) memory)
      (.State procedure after (Arm64CiliumCallerMOVSTPMemOffset.continuation k) e (finalEnv le) memory) := by
  have leave : InternalRun ge 6
      (.State procedure .Sskip
        (.Kloop1 Arm64CiliumCallerMOVSTPMemOffset.body .Sbreak
          (.Kseq Arm64CiliumCallerMOVSTPMemOffset.rest (Arm64CiliumCallerMOVSTPMemOffset.continuation k)))
        e (resultEnv le) memory)
      (.State procedure after (Arm64CiliumCallerMOVSTPMemOffset.continuation k) e (finalEnv le) memory) := by
    apply internalRun_of_steps
    all_goals
      simp only [rest_source,steps,InternalPath,InternalState,CC.doStep,CC.typeof,
        plus_zero,CC.PTree.gss,resultEnv,finalEnv,
        ite_true,ite_false,Bool.false_eq_true,true_and,and_true,CC.E0,CC.Eapp,List.nil_append]
  exact (execute e le memory _).trans leave

/-- The actual preceding original store-choice/input prefix and numeric body
compose79 internal steps to the ORIGINAL GPR20 reader with offset16. -/
theorem from_alignment (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (storeMode : le.get ___a64_pm_load = some (.Vint (0#32))) :
    InternalRun ge 79 (.State procedure Arm64CiliumCallerMOVSTPAlignment.after k e le memory)
      (.State procedure after (Arm64CiliumCallerMOVSTPMemOffset.continuation k) e (finalEnv le) memory) :=
  (Arm64CiliumCallerMOVSTPMemOffset.from_alignment e le memory k storeMode).trans (advance e le memory k)

/-- The actual numeric assignments derive prepost0/noindex0/base16/result16/off16. -/
theorem values (le : CC.TempEnv) :
    (finalEnv le).get ___kprog_a64_mbo_prepost__8 = some (.Vint (0#32)) ∧
    (finalEnv le).get ___kprog_a64_mbo_has_index__8 = some (.Vint (0#32)) ∧
    (finalEnv le).get ___kprog_a64_mbo_base__8 = some (.Vlong (16#64)) ∧
    (finalEnv le).get ___a64_mbo_result__8 = some (.Vlong (16#64)) ∧
    (finalEnv le).get ___a64_mwg_off = some (.Vlong (16#64)) := by
  unfold finalEnv resultEnv
  refine ⟨?_,?_,?_,?_,?_⟩
  · rw [CC.PTree.gso ___a64_mwg_off ___kprog_a64_mbo_prepost__8 _ _ (by decide +kernel), CC.PTree.gso ___a64_mwg_off ___kprog_a64_mbo_prepost__8 _ _ (by decide +kernel), CC.PTree.gso ___a64_mbo_result__8 ___kprog_a64_mbo_prepost__8 _ _ (by decide +kernel), CC.PTree.gso ___kprog_a64_mbo_result__8 ___kprog_a64_mbo_prepost__8 _ _ (by decide +kernel), CC.PTree.gso ___kprog_a64_mbo_base__8 ___kprog_a64_mbo_prepost__8 _ _ (by decide +kernel), CC.PTree.gso _t'468 ___kprog_a64_mbo_prepost__8 _ _ (by decide +kernel), CC.PTree.gso ___kprog_a64_mbo_has_index__8 ___kprog_a64_mbo_prepost__8 _ _ (by decide +kernel), CC.PTree.gso _t'467 ___kprog_a64_mbo_prepost__8 _ _ (by decide +kernel), CC.PTree.gss]
  · rw [CC.PTree.gso ___a64_mwg_off ___kprog_a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gso ___a64_mwg_off ___kprog_a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gso ___a64_mbo_result__8 ___kprog_a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gso ___kprog_a64_mbo_result__8 ___kprog_a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gso ___kprog_a64_mbo_base__8 ___kprog_a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gso _t'468 ___kprog_a64_mbo_has_index__8 _ _ (by decide +kernel), CC.PTree.gss]
  · rw [CC.PTree.gso ___a64_mwg_off ___kprog_a64_mbo_base__8 _ _ (by decide +kernel), CC.PTree.gso ___a64_mwg_off ___kprog_a64_mbo_base__8 _ _ (by decide +kernel), CC.PTree.gso ___a64_mbo_result__8 ___kprog_a64_mbo_base__8 _ _ (by decide +kernel), CC.PTree.gso ___kprog_a64_mbo_result__8 ___kprog_a64_mbo_base__8 _ _ (by decide +kernel), CC.PTree.gss]
  · rw [CC.PTree.gso ___a64_mwg_off ___a64_mbo_result__8 _ _ (by decide +kernel), CC.PTree.gso ___a64_mwg_off ___a64_mbo_result__8 _ _ (by decide +kernel), CC.PTree.gss]
  · rw [CC.PTree.gss]


end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPMemOffsetNumeric
