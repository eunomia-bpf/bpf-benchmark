import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterMask20

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterScalar20
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderTailValues (Storage)

private structure Parts where
  tagged : CC.Stmt
  tags : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "original STP scalar writer expected {ctor}"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPWriterWord20.after)) none
    let outer ← peel original ``CC.Stmt.Ssequence 2
    let skip ← peel outer[1]! ``CC.Stmt.Ssequence 2
    let tail ← peel skip[1]! ``CC.Stmt.Ssequence 2
    let guarded ← peel tail[0]! ``CC.Stmt.Ssequence 2
    let branch ← peel guarded[1]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_scalar_word_tail
      (← Lean.Meta.mkAppM ``Parts.mk #[branch[1]!,tail[1]!])

noncomputable def stage : CC.Stmt := Arm64CiliumCallerMOVSTPWriterWord20.after
noncomputable def after : CC.Stmt := parts.tags

theorem source : stage = .Ssequence
    (.Ssequence
      (.Sifthenelse (.Ebinop .Oeq (.Etempvar ___a64_mwg_tag CC.tuchar)
        (.Econst_int (0#32) CC.tuint) CC.tint)
        (.Sset _t'509 (.Ecast (.Econst_int (0#32) CC.tuint) CC.tuint))
        (.Sset _t'509 (.Ecast (.Etempvar ___a64_mwg_tag CC.tuchar) CC.tuint)))
      (.Sset ___a64_stw_tag__2 (.Ecast (.Etempvar _t'509 CC.tuint) CC.tuchar)))
    (.Ssequence (.Sifthenelse (.Econst_int (CC.Integers.Int.repr 0) CC.tint) .Sskip .Sskip)
    (.Ssequence
    (.Ssequence
      (.Sifthenelse (.Ebinop .Oeq (.Etempvar ___a64_mwg_tag CC.tuchar)
        (.Econst_int (CC.Integers.Int.repr 4) CC.tuint) CC.tint)
        (.Sset _t'512 (.Econst_int (CC.Integers.Int.repr 1) CC.tint))
        (.Sset _t'512 (.Ecast
          (.Ebinop .Oeq (.Etempvar ___a64_mwg_tag CC.tuchar)
            (.Econst_int (CC.Integers.Int.repr 10) CC.tuint) CC.tint) CC.tbool)))
      (.Sifthenelse (.Etempvar _t'512 CC.tint) parts.tagged .Sskip)) after)) := rfl

private theorem tag0 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (tag : le.get ___a64_mwg_tag = some (.Vint (0#32))) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___a64_mwg_tag CC.tuchar)
      (.Econst_int (0#32) CC.tuint) CC.tint) = some (.Vint (1#32)) := by
  simp only [CC.doEvalExpr,tag]
  rfl
private theorem normalized_zero (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (0#32) CC.tuint) CC.tuint) =
      some (.Vint (0#32)) := rfl
private theorem normalized_tag (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get _t'509 = some (.Vint (0#32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar _t'509 CC.tuint) CC.tuchar) =
      some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem normalization_frame (le : CC.TempEnv) (v w : CC.Val) :
    (CC.PTree.set ___a64_stw_tag__2 w (CC.PTree.set _t'509 v le)).get ___a64_mwg_tag =
      le.get ___a64_mwg_tag := by
  rw [CC.PTree.gso ___a64_stw_tag__2 ___a64_mwg_tag _ _ (by decide +kernel),
    CC.PTree.gso _t'509 ___a64_mwg_tag _ _ (by decide +kernel)]
private theorem true_value (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (1#32)) CC.tint memory = some true := rfl

private theorem tag4 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (tag : le.get ___a64_mwg_tag = some (.Vint (0#32))) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___a64_mwg_tag CC.tuchar)
      (.Econst_int (CC.Integers.Int.repr 4) CC.tuint) CC.tint) = some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,tag]
  rfl
private theorem tag10 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (tag : le.get ___a64_mwg_tag = some (.Vint (0#32))) :
    CC.doEvalExpr ge e le memory (.Ecast
      (.Ebinop .Oeq (.Etempvar ___a64_mwg_tag CC.tuchar)
        (.Econst_int (CC.Integers.Int.repr 10) CC.tuint) CC.tint) CC.tbool) = some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,tag]
  rfl
private theorem zero_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Econst_int (CC.Integers.Int.repr 0) CC.tint) =
      some (.Vint (0#32)) := rfl
private theorem zero_type :
    CC.typeof (.Econst_int (CC.Integers.Int.repr 0) CC.tint) = CC.tint := rfl

private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident) (ty : CC.Ty) :
    CC.doEvalExpr ge e le memory (.Etempvar id ty) = le.get id := rfl

private theorem binop_type (op : CC.Binop) (a b : CC.Expr) (ty : CC.Ty) :
    CC.typeof (.Ebinop op a b ty) = ty := rfl
private theorem temp_type (id : CC.Ident) (ty : CC.Ty) :
    CC.typeof (.Etempvar id ty) = ty := rfl
private theorem false_value (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false := rfl

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  CC.PTree.set _t'512 (CC.Val.Vint (0#32))
    (CC.PTree.set ___a64_stw_tag__2 (CC.Val.Vint (0#32))
      (CC.PTree.set _t'509 (CC.Val.Vint (0#32)) le))

/-- A reached scalar tag0 skips the complete original tagged unmaterialization
and payload-write branch after normalizing the scalar tag. The whole heap is preserved. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (tag : le.get ___a64_mwg_tag = some (.Vint (0#32))) (k : CC.Cont) :
    InternalRun ge 17 (.State procedure stage k e le memory)
      (.State procedure after k e (resultEnv le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp only [source,steps,InternalPath,InternalState,CC.doStep,zero_value,zero_type,tag0,normalized_zero,normalized_tag,normalization_frame,
      true_value,tag4,tag10,temp_value,
      tag,CC.PTree.gss,binop_type,temp_type,false_value,ite_true,ite_false,Bool.false_eq_true,resultEnv,eq_self,true_and,and_true,CC.E0,CC.Eapp,List.nil_append] <;> trivial

theorem temp_frame (le : CC.TempEnv) (id : CC.Ident) (different : id ≠ _t'512)
    (tag : id ≠ ___a64_stw_tag__2) (temporary : id ≠ _t'509) :
    (resultEnv le).get id = le.get id := by
  unfold resultEnv
  rw [CC.PTree.gso _t'512 id _ _ (Ne.symm different),
    CC.PTree.gso ___a64_stw_tag__2 id _ _ (Ne.symm tag),
    CC.PTree.gso _t'509 id _ _ (Ne.symm temporary)]

/-- The same selected word store and original mask/action compose with the
actual scalar skip, without a payload store, callback purity or final-state premise. -/
theorem from_mask {m before : CC.Mem} (header : Storage m) (value : BitVec 64)
    (writable : CC.Mem.validAccess before .Mint64 (header.block 0) 16 .Writable = true)
    (le : CC.TempEnv)
    (width : le.get ___a64_stw_width__2 = some (.Vint (8#32)))
    (index : le.get ___a64_stw_index__2 = some (.Vlong (16#64)))
    (stored : le.get ___a64_loss_value__1 = some (.Vlong value))
    (tag : le.get ___a64_mwg_tag = some (.Vint (0#32))) (k : CC.Cont) :
    ∃ word : Arm64CiliumCallerMOVSTPWriterWord20.Store (before := before) header value,
      InternalRun ge 51
        (.State procedure Arm64CiliumCallerMOVSTPWriterMask20.stage k (allocation m).1 le before)
        (.State procedure after k (allocation m).1
          (resultEnv (Arm64CiliumCallerMOVSTPWriterMask20.resultEnv le value)) word.after) := by
  obtain ⟨word,wordRun⟩ := Arm64CiliumCallerMOVSTPWriterMask20.write_and_advance header value writable
    le width index stored k
  have nextTag : (Arm64CiliumCallerMOVSTPWriterMask20.resultEnv le value).get ___a64_mwg_tag =
      some (.Vint (0#32)) :=
    (Arm64CiliumCallerMOVSTPWriterMask20.temp_frame le value ___a64_mwg_tag (by decide +kernel)
      (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)).trans tag
  exact ⟨word,wordRun.trans (execute (allocation m).1 _ word.after nextTag k)⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterScalar20
