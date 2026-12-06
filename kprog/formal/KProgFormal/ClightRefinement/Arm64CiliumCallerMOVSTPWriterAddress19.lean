import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterSP19

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterAddress19
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  body : CC.Stmt
  innerBody : CC.Stmt
  rest : CC.Stmt
  after : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual stack address expected {ctor}, got {node.getAppFn}"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPWriterSP19.after)) none
    let group ← peel original ``CC.Stmt.Sloop 2
    let offset ← peel group[0]! ``CC.Stmt.Ssequence 2
    let width ← peel offset[1]! ``CC.Stmt.Ssequence 2
    let value ← peel width[1]! ``CC.Stmt.Ssequence 2
    let outer ← peel value[1]! ``CC.Stmt.Ssequence 2
    let loop ← peel outer[0]! ``CC.Stmt.Sloop 2
    let index ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let tagIndex ← peel index[1]! ``CC.Stmt.Ssequence 2
    let storeWidth ← peel tagIndex[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_stack_store_address
      (← Lean.Meta.mkAppM ``Parts.mk #[group[0]!,loop[0]!,outer[1]!,storeWidth[1]!])

noncomputable def stage : CC.Stmt := Arm64CiliumCallerMOVSTPWriterSP19.after
noncomputable def body : CC.Stmt := parts.body
noncomputable def innerBody : CC.Stmt := parts.innerBody
noncomputable def rest : CC.Stmt := parts.rest
noncomputable def after : CC.Stmt := parts.after
noncomputable def continuation (k : CC.Cont) : CC.Cont :=
  .Kloop1 innerBody .Sbreak (.Kseq rest (.Kloop1 body .Sbreak k))

theorem source : stage = .Sloop body .Sbreak := rfl
theorem body_source : body = .Ssequence
    (.Sset ___a64_loss_off__2 (.Ebinop .Oadd (.Etempvar ___a64_mwr_base__2 CC.tlong)
      (.Etempvar ___a64_mwr_off__2 CC.tlong) CC.tlong))
    (.Ssequence (.Sset ___a64_loss_width__2 (.Ecast (.Etempvar ___a64_l_width__1 CC.tuchar) CC.tuchar))
      (.Ssequence (.Sset ___a64_loss_value__2 (.Etempvar ___a64_mwg_value__1 CC.tulong))
        (.Ssequence (.Sloop innerBody .Sbreak) rest))) := rfl
theorem inner_source : innerBody = .Ssequence
    (.Sset ___a64_stw_index__4 (.Ebinop .Oadd
      (.Ecast (.Econst_long (CC.Integers.Int64.repr 32) CC.tlong) CC.tulong)
      (.Ecast (.Etempvar ___a64_loss_off__2 CC.tlong) CC.tulong) CC.tulong))
    (.Ssequence (.Sset ___a64_stw_tag_index__4 (.Etempvar ___a64_stw_index__4 CC.tulong))
      (.Ssequence (.Sset ___a64_stw_width__4 (.Ecast (.Etempvar ___a64_loss_width__2 CC.tuchar) CC.tuchar))
        after)) := rfl

private theorem offset_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (sp : BitVec 64)
    (base : le.get ___a64_mwr_base__2 = some (.Vlong sp))
    (offset : le.get ___a64_mwr_off__2 = some (.Vlong (24#64))) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oadd (.Etempvar ___a64_mwr_base__2 CC.tlong)
      (.Etempvar ___a64_mwr_off__2 CC.tlong) CC.tlong) = some (.Vlong (sp + (24#64))) := by
  simp only [CC.doEvalExpr,base,offset]
  rfl
private theorem width_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (.Vint (8#32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id CC.tuchar) CC.tuchar) = some (.Vint (8#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem index_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (sp : BitVec 64)
    (read : le.get ___a64_loss_off__2 = some (.Vlong sp)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oadd
      (.Ecast (.Econst_long (CC.Integers.Int64.repr 32) CC.tlong) CC.tulong)
      (.Ecast (.Etempvar ___a64_loss_off__2 CC.tlong) CC.tulong) CC.tulong) =
      some (.Vlong ((32#64) + sp)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident) (ty : CC.Ty) :
    CC.doEvalExpr ge e le memory (.Etempvar id ty) = le.get id := rfl

noncomputable def resultEnv (le : CC.TempEnv) (sp value : BitVec 64) : CC.TempEnv :=
  CC.PTree.set ___a64_stw_width__4 (CC.Val.Vint (8#32))
    (CC.PTree.set ___a64_stw_tag_index__4 (CC.Val.Vlong ((32#64) + sp))
      (CC.PTree.set ___a64_stw_index__4 (CC.Val.Vlong ((32#64) + sp))
      (CC.PTree.set ___a64_loss_value__2 (CC.Val.Vlong value)
        (CC.PTree.set ___a64_loss_width__2 (CC.Val.Vint (8#32))
          (CC.PTree.set ___a64_loss_off__2 (CC.Val.Vlong sp) le)))))

/-- Twenty-one original STP steps derive signed SP+24, width and numeric value,
then the stack index, tag index and width. No data store or alternative body is replaced. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (sp value : BitVec 64)
    (base : le.get ___a64_mwr_base__2 = some (.Vlong sp))
    (offset : le.get ___a64_mwr_off__2 = some (.Vlong (24#64)))
    (width : le.get ___a64_l_width__1 = some (.Vint (8#32)))
    (stored : le.get ___a64_mwg_value__1 = some (.Vlong value)) (k : CC.Cont) :
    InternalRun ge 21 (.State procedure stage k e le memory)
      (.State procedure after (continuation k) e (resultEnv le (sp + (24#64)) value) memory) := by
  have offsetEval := offset_value e le memory sp base offset
  have indexEval (temps : CC.TempEnv) (read : temps.get ___a64_loss_off__2 = some (.Vlong (sp + (24#64)))) :
      CC.doEvalExpr ge e temps memory (.Ebinop .Oadd
        (.Ecast (.Econst_long (CC.Integers.Int64.repr 32) CC.tlong) CC.tulong)
        (.Ecast (.Etempvar ___a64_loss_off__2 CC.tlong) CC.tulong) CC.tulong) =
        some (.Vlong ((32#64) + (sp + (24#64)))) :=
    index_value e temps memory (sp + (24#64)) read
  have widthFrame : ∀ v, (CC.PTree.set ___a64_loss_off__2 v le).get ___a64_l_width__1 = le.get ___a64_l_width__1 :=
    fun v => CC.PTree.gso _ _ _ _ (by decide +kernel)
  have valueFrame : ∀ a b, (CC.PTree.set ___a64_loss_width__2 b
      (CC.PTree.set ___a64_loss_off__2 a le)).get ___a64_mwg_value__1 = le.get ___a64_mwg_value__1 := by
    intro a b
    rw [CC.PTree.gso ___a64_loss_width__2 ___a64_mwg_value__1 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_loss_off__2 ___a64_mwg_value__1 _ _ (by decide +kernel)]
  have offsetFrame : ∀ a b c, (CC.PTree.set ___a64_loss_value__2 c (CC.PTree.set ___a64_loss_width__2 b
      (CC.PTree.set ___a64_loss_off__2 a le))).get ___a64_loss_off__2 = some a := by
    intro a b c
    rw [CC.PTree.gso ___a64_loss_value__2 ___a64_loss_off__2 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_loss_width__2 ___a64_loss_off__2 _ _ (by decide +kernel),CC.PTree.gss]
  have lossWidthFrame : ∀ a b c d f, (CC.PTree.set ___a64_stw_tag_index__4 f
      (CC.PTree.set ___a64_stw_index__4 d
      (CC.PTree.set ___a64_loss_value__2 c (CC.PTree.set ___a64_loss_width__2 b
        (CC.PTree.set ___a64_loss_off__2 a le))))).get ___a64_loss_width__2 = some b := by
    intro a b c d f
    rw [CC.PTree.gso ___a64_stw_tag_index__4 ___a64_loss_width__2 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_stw_index__4 ___a64_loss_width__2 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_loss_value__2 ___a64_loss_width__2 _ _ (by decide +kernel),CC.PTree.gss]
  apply internalRun_of_steps
  all_goals
    simp only [source,body_source,inner_source,steps,InternalPath,InternalState,CC.doStep,
      offsetEval,width_value,indexEval,temp_value,widthFrame,valueFrame,offsetFrame,lossWidthFrame,
      base,offset,width,stored,CC.PTree.gss,resultEnv,continuation,
      eq_self,true_and,and_true,CC.E0,CC.Eapp,List.nil_append] <;> trivial

theorem temp_frame (le : CC.TempEnv) (sp value : BitVec 64) (id : CC.Ident)
    (h0 : id ≠ ___a64_loss_off__2) (h1 : id ≠ ___a64_loss_width__2) (h2 : id ≠ ___a64_loss_value__2)
    (h3 : id ≠ ___a64_stw_index__4) (h4 : id ≠ ___a64_stw_width__4)
    (h5 : id ≠ ___a64_stw_tag_index__4) :
    (resultEnv le sp value).get id = le.get id := by
  unfold resultEnv
  rw [CC.PTree.gso ___a64_stw_width__4 id _ _ (Ne.symm h4),
    CC.PTree.gso ___a64_stw_tag_index__4 id _ _ (Ne.symm h5),
    CC.PTree.gso ___a64_stw_index__4 id _ _ (Ne.symm h3),
    CC.PTree.gso ___a64_loss_value__2 id _ _ (Ne.symm h2),
    CC.PTree.gso ___a64_loss_width__2 id _ _ (Ne.symm h1),CC.PTree.gso ___a64_loss_off__2 id _ _ (Ne.symm h0)]

theorem values (le : CC.TempEnv) (sp value : BitVec 64) :
    (resultEnv le sp value).get ___a64_loss_off__2 = some (.Vlong sp) ∧
    (resultEnv le sp value).get ___a64_stw_index__4 = some (.Vlong ((32#64) + sp)) ∧
    (resultEnv le sp value).get ___a64_stw_width__4 = some (.Vint (8#32)) ∧
    (resultEnv le sp value).get ___a64_loss_value__2 = some (.Vlong value) := by
  refine ⟨?_,?_,?_,?_⟩
  · unfold resultEnv
    rw [CC.PTree.gso ___a64_stw_width__4 ___a64_loss_off__2 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_stw_tag_index__4 ___a64_loss_off__2 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_stw_index__4 ___a64_loss_off__2 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_loss_value__2 ___a64_loss_off__2 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_loss_width__2 ___a64_loss_off__2 _ _ (by decide +kernel)]
    exact CC.PTree.gss _ _ _
  · unfold resultEnv
    rw [CC.PTree.gso ___a64_stw_width__4 ___a64_stw_index__4 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_stw_tag_index__4 ___a64_stw_index__4 _ _ (by decide +kernel)]
    exact CC.PTree.gss _ _ _
  · unfold resultEnv
    exact CC.PTree.gss _ _ _
  · unfold resultEnv
    rw [CC.PTree.gso ___a64_stw_width__4 ___a64_loss_value__2 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_stw_tag_index__4 ___a64_loss_value__2 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_stw_index__4 ___a64_loss_value__2 _ _ (by decide +kernel)]
    exact CC.PTree.gss _ _ _

/-- Actual reached SP=-32 and copiedoffset24 yield original stack index24. -/
theorem index24 (le : CC.TempEnv) (value : BitVec 64) :
    (resultEnv le (Arm64CiliumCallerSPPreindex.delta + (24#64)) value).get ___a64_stw_index__4 =
      some (.Vlong (24#64)) := by
  rw [(values le (Arm64CiliumCallerSPPreindex.delta + (24#64)) value).2.1]
  rfl

/-- The exported tag-index copy retains the reached second-slot index. -/
theorem tag_index24 (le : CC.TempEnv) (value : BitVec 64) :
    (resultEnv le (Arm64CiliumCallerSPPreindex.delta + (24#64)) value).get ___a64_stw_tag_index__4 =
      some (.Vlong (24#64)) := by
  unfold resultEnv
  rw [CC.PTree.gso ___a64_stw_width__4 ___a64_stw_tag_index__4 _ _ (by decide +kernel),
    CC.PTree.gss]
  rfl

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterAddress19
