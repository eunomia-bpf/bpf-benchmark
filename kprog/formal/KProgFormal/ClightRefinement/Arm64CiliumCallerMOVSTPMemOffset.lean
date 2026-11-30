import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPAlignment

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPMemOffset
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  rest : CC.Stmt
  hasSetup : CC.Stmt
  sourceSetup : CC.Stmt
  immSet : CC.Stmt
  indexSet : CC.Stmt
  selectIndex : CC.Stmt
  indexed : CC.Stmt
  afterIndex : CC.Stmt

private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual caller memory-offset prefix changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(s_trusted_arm64_arm64_sim_xdp_468)) none
    let outer ← peel original ``CC.Stmt.Ssequence 2
    let loop ← peel outer[0]! ``CC.Stmt.Sloop 2
    let b0 ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let b1 ← peel b0[1]! ``CC.Stmt.Ssequence 2
    let b2 ← peel b1[1]! ``CC.Stmt.Ssequence 2
    let b3 ← peel b2[1]! ``CC.Stmt.Ssequence 2
    let b4 ← peel b3[1]! ``CC.Stmt.Ssequence 2
    let choose ← peel b4[0]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_mem_offset_prefix
      (← Lean.Meta.mkAppM ``Parts.mk #[outer[1]!,b0[0]!,b1[0]!,b2[0]!,b3[0]!,b4[0]!,choose[1]!,b4[1]!])

noncomputable def stage : CC.Stmt := s_trusted_arm64_arm64_sim_xdp_468
noncomputable def rest : CC.Stmt := parts.rest
private noncomputable def hasSetup : CC.Stmt := parts.hasSetup
private noncomputable def sourceSetup : CC.Stmt := parts.sourceSetup
private noncomputable def immSet : CC.Stmt := parts.immSet
private noncomputable def indexSet : CC.Stmt := parts.indexSet
private noncomputable def selectIndex : CC.Stmt := parts.selectIndex
noncomputable def afterIndex : CC.Stmt := parts.afterIndex
noncomputable def body : CC.Stmt := .Ssequence hasSetup (.Ssequence sourceSetup
  (.Ssequence immSet (.Ssequence indexSet (.Ssequence selectIndex afterIndex))))

theorem source : stage = .Ssequence (.Sloop body .Sbreak) rest := rfl
private theorem has_source : hasSetup = .Ssequence
    (.Sifthenelse (.Ebinop .One (.Econst_int (255#32) CC.tuint) (.Econst_int (255#32) CC.tuint) CC.tint)
      (.Sset _t'457 (.Ecast (.Econst_int (1#32) CC.tint) CC.tint))
      (.Sset _t'457 (.Ecast (.Econst_int (0#32) CC.tint) CC.tint)))
    (.Sset ___a64_mbo_has_index__8 (.Ecast (.Ecast (.Etempvar _t'457 CC.tint) CC.tuchar) CC.tuchar)) := rfl
private theorem source_source : sourceSetup = .Ssequence
    (.Sifthenelse (.Etempvar ___a64_mbo_has_index__8 CC.tuchar)
      (.Sset _t'458 (.Ecast (.Econst_int (0#32) CC.tuint) CC.tuint))
      (.Sset _t'458 (.Ecast (.Econst_int (1#32) CC.tuint) CC.tuint)))
    (.Sset ___a64_mbo_isrc__8 (.Ecast (.Ecast (.Etempvar _t'458 CC.tuint) CC.tuchar) CC.tuchar)) := rfl
private theorem imm_source : immSet =
    .Sset ___a64_mbo_imm__8 (.Econst_long (16#64) CC.tulong) := rfl
private theorem index_source : indexSet =
    .Sset ___a64_mbo_index__8 (.Ecast (.Econst_int (0#32) CC.tint) CC.tulong) := rfl
private theorem select_source : selectIndex = .Sifthenelse
    (.Ebinop .Oeq (.Etempvar ___a64_mbo_isrc__8 CC.tuchar) (.Econst_int (0#32) CC.tuint) CC.tint)
    parts.indexed .Sskip := rfl

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  CC.PTree.set ___a64_mbo_index__8 (CC.Val.Vlong (0#64))
    (CC.PTree.set ___a64_mbo_imm__8 (CC.Val.Vlong (16#64))
      (CC.PTree.set ___a64_mbo_isrc__8 (CC.Val.Vint (1#32))
        (CC.PTree.set _t'458 (CC.Val.Vint (1#32))
          (CC.PTree.set ___a64_mbo_has_index__8 (CC.Val.Vint (0#32))
            (CC.PTree.set _t'457 (CC.Val.Vint (0#32)) le)))))

private theorem temp_value (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (id : CC.Ident) (ty : CC.Ty) :
    CC.doEvalExpr world e le memory (.Etempvar id ty) = le.get id := rfl

private theorem has_condition (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr world e le memory
      (.Ebinop .One (.Econst_int (255#32) CC.tuint) (.Econst_int (255#32) CC.tuint) CC.tint) =
      some (.Vint (0#32)) := rfl
private theorem zero_value (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr world e le memory (.Ecast (.Econst_int (0#32) CC.tint) CC.tint) =
      some (.Vint (0#32)) := rfl
private theorem one_value (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr world e le memory (.Ecast (.Econst_int (1#32) CC.tuint) CC.tuint) =
      some (.Vint (1#32)) := rfl
private theorem has_value (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get _t'457 = some (.Vint (0#32))) :
    CC.doEvalExpr world e le memory (.Ecast (.Ecast (.Etempvar _t'457 CC.tint) CC.tuchar) CC.tuchar) =
      some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem isrc_value (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get _t'458 = some (.Vint (1#32))) :
    CC.doEvalExpr world e le memory (.Ecast (.Ecast (.Etempvar _t'458 CC.tuint) CC.tuchar) CC.tuchar) =
      some (.Vint (1#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem select_value (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_mbo_isrc__8 = some (.Vint (1#32))) :
    CC.doEvalExpr world e le memory
      (.Ebinop .Oeq (.Etempvar ___a64_mbo_isrc__8 CC.tuchar) (.Econst_int (0#32) CC.tuint) CC.tint) =
      some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem immediate_value (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr world e le memory (.Econst_long (16#64) CC.tulong) =
      some (.Vlong (16#64)) := rfl
private theorem index_value (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr world e le memory (.Ecast (.Econst_int (0#32) CC.tint) CC.tulong) =
      some (.Vlong (0#64)) := rfl
private theorem bool_zero (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false ∧
    CC.Cop.boolVal (.Vint (0#32)) CC.tuchar memory = some false := ⟨rfl,rfl⟩

/-- The six actual assignments retain every other temporary lookup. -/
theorem temp_frame (le : CC.TempEnv) (id : CC.Ident)
    (h0 : id ≠ _t'457) (h1 : id ≠ ___a64_mbo_has_index__8) (h2 : id ≠ _t'458)
    (h3 : id ≠ ___a64_mbo_isrc__8) (h4 : id ≠ ___a64_mbo_imm__8) (h5 : id ≠ ___a64_mbo_index__8) :
    (resultEnv le).get id = le.get id := by
  unfold resultEnv
  rw [CC.PTree.gso ___a64_mbo_index__8 id _ _ (Ne.symm h5),
    CC.PTree.gso ___a64_mbo_imm__8 id _ _ (Ne.symm h4),
    CC.PTree.gso ___a64_mbo_isrc__8 id _ _ (Ne.symm h3),
    CC.PTree.gso _t'458 id _ _ (Ne.symm h2),
    CC.PTree.gso ___a64_mbo_has_index__8 id _ _ (Ne.symm h1),
    CC.PTree.gso _t'457 id _ _ (Ne.symm h0)]

/-- Actual first STP immediate16/index0 inputs, before its distinct original numeric computation. -/
theorem values (le : CC.TempEnv) :
    (resultEnv le).get ___a64_mbo_has_index__8 = some (.Vint (0#32)) ∧
    (resultEnv le).get ___a64_mbo_isrc__8 = some (.Vint (1#32)) ∧
    (resultEnv le).get ___a64_mbo_imm__8 = some (.Vlong (16#64)) ∧
    (resultEnv le).get ___a64_mbo_index__8 = some (.Vlong (0#64)) := by
  have keys : ___a64_mbo_index__8 ≠ ___a64_mbo_has_index__8 ∧
      ___a64_mbo_imm__8 ≠ ___a64_mbo_has_index__8 ∧ ___a64_mbo_isrc__8 ≠ ___a64_mbo_has_index__8 ∧
      _t'458 ≠ ___a64_mbo_has_index__8 ∧ ___a64_mbo_index__8 ≠ ___a64_mbo_isrc__8 ∧
      ___a64_mbo_imm__8 ≠ ___a64_mbo_isrc__8 ∧ ___a64_mbo_index__8 ≠ ___a64_mbo_imm__8 := by decide +kernel
  rcases keys with ⟨a,b,c,d,e,f,g⟩
  unfold resultEnv
  refine ⟨?_,?_,?_,?_⟩
  · rw [CC.PTree.gso ___a64_mbo_index__8 ___a64_mbo_has_index__8 _ _ a,
      CC.PTree.gso ___a64_mbo_imm__8 ___a64_mbo_has_index__8 _ _ b,
      CC.PTree.gso ___a64_mbo_isrc__8 ___a64_mbo_has_index__8 _ _ c,
      CC.PTree.gso _t'458 ___a64_mbo_has_index__8 _ _ d,CC.PTree.gss]
  · rw [CC.PTree.gso ___a64_mbo_index__8 ___a64_mbo_isrc__8 _ _ e,
      CC.PTree.gso ___a64_mbo_imm__8 ___a64_mbo_isrc__8 _ _ f,CC.PTree.gss]
  · rw [CC.PTree.gso ___a64_mbo_index__8 ___a64_mbo_imm__8 _ _ g,CC.PTree.gss]
  · exact CC.PTree.gss _ _ _

private theorem selected_after (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr world e
      (CC.PTree.set ___a64_mbo_index__8 (CC.Val.Vlong (0#64))
        (CC.PTree.set ___a64_mbo_imm__8 (CC.Val.Vlong (16#64))
          (CC.PTree.set ___a64_mbo_isrc__8 (CC.Val.Vint (1#32))
            (CC.PTree.set _t'458 (CC.Val.Vint (1#32))
              (CC.PTree.set ___a64_mbo_has_index__8 (CC.Val.Vint (0#32))
                (CC.PTree.set _t'457 (CC.Val.Vint (0#32)) le))))))
      memory
      (.Ebinop .Oeq (.Etempvar ___a64_mbo_isrc__8 CC.tuchar) (.Econst_int (0#32) CC.tuint) CC.tint) =
      some (.Vint (0#32)) :=
  select_value world e (resultEnv le) memory (values le).2.1

/-- The original flag/immediate/index prefix, retaining its unselected index branch. -/
theorem execute (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun world 25 (.State procedure stage k e le memory)
      (.State procedure afterIndex (.Kloop1 body .Sbreak (.Kseq rest k)) e (resultEnv le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp only [source,body,has_source,source_source,imm_source,index_source,select_source,
      steps,InternalPath,InternalState,CC.doStep,CC.typeof,temp_value,
      has_condition,zero_value,one_value,has_value,isrc_value,selected_after,immediate_value,index_value,
      (bool_zero memory).1,(bool_zero memory).2,CC.PTree.gss,
      resultEnv,ite_true,ite_false,Bool.false_eq_true,true_and,and_true,CC.E0,CC.Eapp,List.nil_append] <;> trivial

private structure EntryParts where
  load : CC.Stmt
  second : CC.Stmt
  postindex : CC.Stmt
private noncomputable def entryParts : EntryParts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual STP store choice changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPAlignment.after)) none
    let outer ← peel original ``CC.Stmt.Ssequence 2
    let choose ← peel outer[0]! ``CC.Stmt.Sifthenelse 3
    let stores ← peel choose[2]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_stp_store_choice
      (← Lean.Meta.mkAppM ``EntryParts.mk #[choose[1]!,stores[1]!,outer[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_stp_entry_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def load : CC.Stmt := by run_tac cache (← `(entryParts.load))
private noncomputable def second : CC.Stmt := by run_tac cache (← `(entryParts.second))
private noncomputable def postindex : CC.Stmt := by run_tac cache (← `(entryParts.postindex))
private theorem entry_source : Arm64CiliumCallerMOVSTPAlignment.after = .Ssequence
    (.Sifthenelse (.Etempvar ___a64_pm_load CC.tint) load
      (.Ssequence (.Sloop s_trusted_arm64_arm64_sim_xdp_468 s_trusted_arm64_arm64_sim_xdp_469) second))
    postindex := rfl
noncomputable def continuation (k : CC.Cont) : CC.Cont :=
  .Kloop1 s_trusted_arm64_arm64_sim_xdp_468 s_trusted_arm64_arm64_sim_xdp_469
    (.Kseq second (.Kseq postindex k))
private theorem load_type : CC.typeof (.Etempvar ___a64_pm_load CC.tint) = CC.tint := rfl

/-- The actual loadfalse selects the ORIGINAL first store while retaining
its second-slot and final-postindex continuations and complete load alternative. -/
theorem ready (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (storeMode : le.get ___a64_pm_load = some (.Vint (0#32))) :
    InternalRun ge 4 (.State procedure Arm64CiliumCallerMOVSTPAlignment.after k e le memory)
      (.State procedure stage (continuation k) e le memory) := by
  apply internalRun_of_steps
  all_goals
    simp only [entry_source,stage,continuation,steps,InternalPath,InternalState,CC.doStep,
      load_type,temp_value,storeMode,(bool_zero memory).1,
      ite_true,ite_false,Bool.false_eq_true,true_and,and_true,CC.E0,CC.Eapp,List.nil_append]

/-- Four real entry steps and25 original offset-input steps preserve the
SAME reached heap. The numeric effective-offset calculation remains next. -/
theorem from_alignment (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (storeMode : le.get ___a64_pm_load = some (.Vint (0#32))) :
    InternalRun ge 29 (.State procedure Arm64CiliumCallerMOVSTPAlignment.after k e le memory)
      (.State procedure afterIndex (.Kloop1 body .Sbreak (.Kseq rest (continuation k)))
        e (resultEnv le) memory) :=
  (ready e le memory k storeMode).trans (execute ge e le memory (continuation k))

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPMemOffset
