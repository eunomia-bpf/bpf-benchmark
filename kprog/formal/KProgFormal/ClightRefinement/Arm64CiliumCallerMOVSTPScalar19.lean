import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPTag19

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPScalar19
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

private structure Parts where
  body : CC.Stmt
  sp : CC.Stmt
  returned : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual STP scalar materialization changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPTag19.after)) none
    let outer ← peel original ``CC.Stmt.Sifthenelse 3
    let loop ← peel outer[2]! ``CC.Stmt.Sloop 2
    let value ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let tag ← peel value[1]! ``CC.Stmt.Ssequence 2
    let pair ← peel tag[1]! ``CC.Stmt.Ssequence 2
    let tail ← peel pair[1]! ``CC.Stmt.Ssequence 2
    let choose ← peel tail[0]! ``CC.Stmt.Sifthenelse 3
    let alternatives ← peel choose[1]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_stp_scalar
      (← Lean.Meta.mkAppM ``Parts.mk #[loop[0]!,alternatives[1]!,alternatives[2]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_stp_scalar_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def body : CC.Stmt := by run_tac cache (← `(parts.body))
private noncomputable def sp : CC.Stmt := by run_tac cache (← `(parts.sp))
private noncomputable def returned : CC.Stmt := by run_tac cache (← `(parts.returned))

theorem source : Arm64CiliumCallerMOVSTPTag19.after = .Sifthenelse
    (.Ebinop .Oeq (.Econst_int (CC.Integers.Int.repr 19) CC.tuint)
      (.Eunop .Oneg (.Econst_int (CC.Integers.Int.repr 1) CC.tint) CC.tint) CC.tint)
    (.Sset ___a64_mwg_value__1 (.Etempvar ___a64_read_value__12 CC.tulong))
    (.Sloop body .Sbreak) := rfl
private noncomputable def pairExpr : CC.Expr :=
  .Ebinop .Omul
    (.Ebinop .Osub (.Ecast (.Etempvar ___a64_mat_tag__12 CC.tuchar) CC.tuint)
      (.Econst_int (CC.Integers.Int.repr 4) CC.tuint) CC.tuint)
    (.Ebinop .Osub (.Ecast (.Etempvar ___a64_mat_tag__12 CC.tuchar) CC.tuint)
      (.Econst_int (CC.Integers.Int.repr 10) CC.tuint) CC.tuint) CC.tuint
private theorem body_source : body = .Ssequence
    (.Sset ___a64_mat_value__12 (.Etempvar ___a64_read_value__12 CC.tulong))
    (.Ssequence (.Sset ___a64_mat_tag__12 (.Ecast (.Etempvar ___a64_read_tag__12 CC.tuchar) CC.tuchar))
      (.Ssequence (.Sset ___a64_mat_pair__12 pairExpr)
        (.Ssequence (.Sifthenelse
          (.Ebinop .Oeq (.Etempvar ___a64_mat_pair__12 CC.tuint) (.Econst_int (0#32) CC.tint) CC.tint)
          (.Sifthenelse
            (.Ebinop .Oeq (.Etempvar ___a64_mat_tag__12 CC.tuchar) (.Econst_int (4#32) CC.tuint) CC.tint)
            sp returned) .Sskip)
          (.Sset ___a64_mwg_value__1 (.Etempvar ___a64_mat_value__12 CC.tulong))))) := rfl
private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (id : CC.Ident) (ty : CC.Ty) : CC.doEvalExpr ge e le memory (.Etempvar id ty) = le.get id := rfl
private theorem temp_type (id : CC.Ident) (ty : CC.Ty) : CC.typeof (.Etempvar id ty) = ty := rfl
private theorem compare_type (a b : CC.Expr) : CC.typeof (.Ebinop .Oeq a b CC.tint) = CC.tint := rfl
private theorem direct_false (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Oeq (.Econst_int (CC.Integers.Int.repr 19) CC.tuint)
        (.Eunop .Oneg (.Econst_int (CC.Integers.Int.repr 1) CC.tint) CC.tint) CC.tint) =
      some (.Vint (0#32)) := rfl
private theorem cast_zero (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_read_tag__12 = some (.Vint (0#32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar ___a64_read_tag__12 CC.tuchar) CC.tuchar) =
      some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem stack_false (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_mat_tag__12 = some (.Vint (0#32))) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Oeq (.Etempvar ___a64_mat_tag__12 CC.tuchar) (.Econst_int (4#32) CC.tuint) CC.tint) =
      some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem return_false (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_mat_tag__12 = some (.Vint (0#32))) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Oeq (.Etempvar ___a64_mat_tag__12 CC.tuchar) (.Econst_int (10#32) CC.tuint) CC.tint) =
      some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem pair_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_mat_tag__12 = some (.Vint (0#32))) :
    CC.doEvalExpr ge e le memory pairExpr = some (.Vint (40#32)) := by
  simp only [pairExpr,CC.doEvalExpr,read]
  rfl
private theorem pair_false (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_mat_pair__12 = some (.Vint (40#32))) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Oeq (.Etempvar ___a64_mat_pair__12 CC.tuint) (.Econst_int (0#32) CC.tint) CC.tint) =
      some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem bool_zero (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false := rfl

noncomputable def resultEnv (le : CC.TempEnv) (value : BitVec 64) : CC.TempEnv :=
  CC.PTree.set ___a64_mwg_value__1 (CC.Val.Vlong value)
    (CC.PTree.set ___a64_mat_pair__12 (CC.Val.Vint (40#32))
      (CC.PTree.set ___a64_mat_tag__12 (CC.Val.Vint (0#32))
        (CC.PTree.set ___a64_mat_value__12 (CC.Val.Vlong value) le)))

/-- Actual reached scalar0 bypasses the original SP/RETURN alternatives;
keep both branches intact. No callback, read or memory write is introduced. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (value : BitVec 64)
    (word : le.get ___a64_read_value__12 = some (.Vlong value))
    (tag : le.get ___a64_read_tag__12 = some (.Vint (0#32))) :
    InternalRun ge 17 (.State procedure Arm64CiliumCallerMOVSTPTag19.after k e le memory)
      (.State procedure .Sskip k e (resultEnv le value) memory) := by
  apply internalRun_of_steps
  all_goals
    simp +decide only [source,body_source,steps,InternalPath,InternalState,CC.doStep,
      temp_value,temp_type,compare_type,direct_false,cast_zero,stack_false,return_false,pair_value,pair_false,bool_zero,
      CC.PTree.gss,CC.PTree.gso,word,tag,resultEnv,
      ite_true,ite_false,Bool.false_eq_true,true_and,and_true,CC.E0,CC.Eapp,List.nil_append]

/-- Only the four actual numeric assignments change caller temporaries. -/
theorem temp_frame (le : CC.TempEnv) (value : BitVec 64) (id : CC.Ident)
    (a : id ≠ ___a64_mat_value__12) (b : id ≠ ___a64_mat_tag__12) (c : id ≠ ___a64_mwg_value__1)
    (d : id ≠ ___a64_mat_pair__12) :
    (resultEnv le value).get id = le.get id := by
  unfold resultEnv
  rw [CC.PTree.gso ___a64_mwg_value__1 id _ _ (Ne.symm c),
    CC.PTree.gso ___a64_mat_pair__12 id _ _ (Ne.symm d),
    CC.PTree.gso ___a64_mat_tag__12 id _ _ (Ne.symm b),
    CC.PTree.gso ___a64_mat_value__12 id _ _ (Ne.symm a)]

theorem values (le : CC.TempEnv) (value : BitVec 64) :
    (resultEnv le value).get ___a64_mwg_value__1 = some (.Vlong value) ∧
    (resultEnv le value).get ___a64_mat_tag__12 = some (.Vint (0#32)) ∧
    (resultEnv le value).get ___a64_mat_value__12 = some (.Vlong value) := by
  unfold resultEnv
  refine ⟨CC.PTree.gss _ _ _,?_,?_⟩
  · rw [CC.PTree.gso ___a64_mwg_value__1 ___a64_mat_tag__12 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_mat_pair__12 ___a64_mat_tag__12 _ _ (by decide +kernel),CC.PTree.gss]
  · rw [CC.PTree.gso ___a64_mwg_value__1 ___a64_mat_value__12 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_mat_pair__12 ___a64_mat_value__12 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_mat_tag__12 ___a64_mat_value__12 _ _ (by decide +kernel),CC.PTree.gss]

/-- Derive the original word/tag/materialization execution from actual reached
slot/cell reads, including its original enclosing loop exits. Scalar tag0 is
an explicit reached observation until realFFI preservation discharges it. -/
theorem from_readers {m memory : CC.Mem} (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m) (value : BitVec 64)
    (wordSlot : CC.Mem.load .Mint64 memory words.block 152 = some (.Vptr (wordCells.block ⟨19,by decide⟩) 0))
    (word : CC.Mem.load .Mint64 memory (wordCells.block ⟨19,by decide⟩) 0 = some (.Vlong value))
    (tagSlot : CC.Mem.load .Mint64 memory tags.block 152 = some (.Vptr (tagCells.block ⟨19,by decide⟩) 0))
    (tag : CC.Mem.load .Mint8unsigned memory (tagCells.block ⟨19,by decide⟩) 0 = some (.Vint (0#32)))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 68
      (.State procedure Arm64CiliumCallerMOVSTPWord19.stage k (allocation m).1 le memory)
      (.State procedure Arm64CiliumCallerMOVSTPWord19.rest k (allocation m).1
        (resultEnv (Arm64CiliumCallerMOVSTPTag19.resultEnv tagCells (0#8)
          (Arm64CiliumCallerMOVSTPWord19.resultEnv wordCells value le)) value) memory) := by
  let wordLe := Arm64CiliumCallerMOVSTPWord19.resultEnv wordCells value le
  let tagLe := Arm64CiliumCallerMOVSTPTag19.resultEnv tagCells (0#8) wordLe
  let grouped := CC.Cont.Kloop1
    (.Ssequence Arm64CiliumCallerMOVSTPWord19.reader Arm64CiliumCallerMOVSTPWord19.afterWord)
    .Sbreak (.Kseq Arm64CiliumCallerMOVSTPWord19.rest k)
  have wordRun := Arm64CiliumCallerMOVSTPWord19.advance words wordCells wordSlot word le k
  have tagRun := Arm64CiliumCallerMOVSTPTag19.advance (tag := 0#8) tags tagCells tagSlot tag wordLe grouped
  have wordRead : wordLe.get ___a64_read_value__12 = some (.Vlong value) := CC.PTree.gss _ _ _
  have reads := Arm64CiliumCallerMOVSTPTag19.values tagCells (0#8) wordLe value wordRead
  have materialize := execute (allocation m).1 tagLe memory grouped value reads.1 reads.2
  have leave : InternalRun ge 3
      (.State procedure .Sskip grouped (allocation m).1 (resultEnv tagLe value) memory)
      (.State procedure Arm64CiliumCallerMOVSTPWord19.rest k (allocation m).1 (resultEnv tagLe value) memory) := by
    apply internalRun_of_steps
    all_goals
      simp only [grouped,steps,InternalPath,InternalState,CC.doStep,CC.E0,CC.Eapp,List.nil_append] <;> trivial
  exact wordRun.trans (tagRun.trans (materialize.trans leave))

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPScalar19
