import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPScalar19
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVAllocation

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriteTag19
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

variable {tag : BitVec 8}

private structure Parts where
  after : CC.Stmt
  tagBody : CC.Stmt
  spBranch : CC.Stmt
  otherBranch : CC.Stmt

private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual GPR19 tag reader changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPWord19.rest)) none
    let outer ← peel original ``CC.Stmt.Ssequence 2
    let loop ← peel outer[0]! ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let tail ← peel body[1]! ``CC.Stmt.Ssequence 2
    let choose ← peel tail[0]! ``CC.Stmt.Sifthenelse 3
    let lt ← peel choose[2]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_gpr19_tag
      (← Lean.Meta.mkAppM ``Parts.mk #[outer[1]!,loop[0]!,choose[1]!,lt[2]!])

noncomputable def stage : CC.Stmt := Arm64CiliumCallerMOVSTPWord19.rest
noncomputable def after : CC.Stmt := parts.after
noncomputable def body : CC.Stmt := parts.tagBody
noncomputable def reader : CC.Stmt := .Sloop body .Sbreak
private noncomputable def ptrTy : CC.Ty := CC.tptr CC.tuchar
private noncomputable def tableTy : CC.Ty := CC.tarray ptrTy 31
private noncomputable def reg : CC.Expr := .Etempvar ___a64_l_reg__70 CC.tulong
private noncomputable def address : CC.Expr := .Ebinop .Oadd (.Evar ___a64_tag_cells tableTy)
  (.Ecast reg CC.tuchar) (CC.tptr ptrTy)
noncomputable def pointerExpr : CC.Expr := .Ederef address ptrTy
noncomputable def tagExpr : CC.Expr := .Ederef (.Etempvar _t'13640 ptrTy) CC.tuchar
private noncomputable def selected : CC.Stmt := .Ssequence
  (.Ssequence (.Sset _t'13640 pointerExpr)
    (.Ssequence (.Sset _t'13641 tagExpr)
      (.Sset _t'545 (.Ecast (.Etempvar _t'13641 CC.tuchar) CC.tuint))))
  (.Sset _t'545 (.Ecast (.Etempvar _t'545 CC.tuint) CC.tuint))

theorem source : stage = .Ssequence reader after := rfl
theorem reader_source : body = .Ssequence
    (.Sset ___a64_l_reg__70 (.Ecast (.Econst_int (CC.Integers.Int.repr 19) CC.tuint) CC.tulong))
    (.Ssequence
      (.Sifthenelse (.Ebinop .Oeq reg (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint)
        parts.spBranch
        (.Sifthenelse (.Ebinop .Olt reg (.Econst_int (CC.Integers.Int.repr 31) CC.tuint) CC.tint)
          selected parts.otherBranch))
      (.Sset ___a64_mwg_tag__1 (.Ecast (.Etempvar _t'545 CC.tuint) CC.tuchar))) := rfl

private theorem address_value_bound (e : CC.Env) (memory : CC.Mem) (table : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,tableTy))
    (le : CC.TempEnv) (read : le.get ___a64_l_reg__70 = some (.Vlong (19#64))) :
    CC.doEvalExpr ge e le memory address = some (.Vptr table (CC.Integers.Ptrofs.repr 152)) := by
  simp only [address,reg,CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,read]
  rfl

private theorem pointer_value_bound (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,tableTy))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (.Vptr cell 0))
    (le : CC.TempEnv) (read : le.get ___a64_l_reg__70 = some (.Vlong (19#64))) :
    CC.doEvalExpr ge e le memory pointerExpr = some (.Vptr cell 0) := by
  unfold pointerExpr
  rw [CC.doEvalExpr,address_value_bound e memory table binding le read]
  change CC.Mem.load .Mint64 memory table 152 = _
  exact slot

/-- The original tag table expression loads the actual slot19 pointer. -/
theorem pointer_value {m memory : CC.Mem} (tags : Table true m) (tagCells : Cells true m)
    (slot : CC.Mem.load .Mint64 memory tags.block 152 = some (.Vptr (tagCells.block ⟨19,by decide⟩) 0))
    (le : CC.TempEnv) (read : le.get ___a64_l_reg__70 = some (.Vlong (19#64))) :
    CC.doEvalExpr ge (allocation m).1 le memory pointerExpr =
      some (.Vptr (tagCells.block ⟨19,by decide⟩) 0) :=
  pointer_value_bound (allocation m).1 memory tags.block (tagCells.block ⟨19,by decide⟩)
    tags.binding slot le read

private theorem tag_value_bound (e : CC.Env) (memory : CC.Mem) (cell : CC.Block)
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint (tag.setWidth 32)))
    (le : CC.TempEnv) (read : le.get _t'13640 = some (.Vptr cell 0)) :
    CC.doEvalExpr ge e le memory tagExpr = some (.Vint (tag.setWidth 32)) := by
  simp only [tagExpr,CC.doEvalExpr,read]
  change CC.Mem.load .Mint8unsigned memory cell 0 = _
  exact stored

/-- The original byte dereference reads the arbitrary actual byte from the same selected cell. -/
theorem tag_value {m memory : CC.Mem} (tagCells : Cells true m)
    (stored : CC.Mem.load .Mint8unsigned memory (tagCells.block ⟨19,by decide⟩) 0 = some (.Vint (tag.setWidth 32)))
    (le : CC.TempEnv) (read : le.get _t'13640 = some (.Vptr (tagCells.block ⟨19,by decide⟩) 0)) :
    CC.doEvalExpr ge (allocation m).1 le memory tagExpr = some (.Vint (tag.setWidth 32)) :=
  tag_value_bound (allocation m).1 memory (tagCells.block ⟨19,by decide⟩) stored le read

private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory
      (.Ecast (.Econst_int (CC.Integers.Int.repr 19) CC.tuint) CC.tulong) = some (.Vlong (19#64)) := rfl
private theorem eq_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__70 = some (.Vlong (19#64))) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Oeq reg (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint) = some (.Vint (0#32)) := by
  simp only [reg,CC.doEvalExpr,read]
  rfl
private theorem lt_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__70 = some (.Vlong (19#64))) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Olt reg (.Econst_int (CC.Integers.Int.repr 31) CC.tuint) CC.tint) = some (.Vint (1#32)) := by
  simp only [reg,CC.doEvalExpr,read]
  rfl
private theorem cast_byte (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (.Vint (tag.setWidth 32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id CC.tuchar) CC.tuint) = some (.Vint (tag.setWidth 32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem cast_uint (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (.Vint (tag.setWidth 32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id CC.tuint) CC.tuint) = some (.Vint (tag.setWidth 32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem tag_mask (tag : BitVec 8) : tag.setWidth 32 &&& (255#32) = tag.setWidth 32 := by
  change tag.setWidth 32 &&& (BitVec.allOnes 8).setWidth 32 = tag.setWidth 32
  rw [← BitVec.setWidth_and,BitVec.and_allOnes]
private theorem cast_tag (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (.Vint (tag.setWidth 32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id CC.tuint) CC.tuchar) =
      some (.Vint (tag.setWidth 32)) := by
  simp only [CC.doEvalExpr,read]
  change some (CC.Val.Vint (tag.setWidth 32 &&& (255#32))) = some (CC.Val.Vint (tag.setWidth 32))
  rw [tag_mask]
private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident) (ty : CC.Ty) :
    CC.doEvalExpr ge e le memory (.Etempvar id ty) = le.get id := rfl
private theorem binop_type (op : CC.Binop) (left right : CC.Expr) (ty : CC.Ty) :
    CC.typeof (.Ebinop op left right ty) = ty := rfl
private theorem bools (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false ∧
    CC.Cop.boolVal (.Vint (1#32)) CC.tint memory = some true := ⟨rfl,rfl⟩

private noncomputable def resultTemps (cell : CC.Block) (tag : BitVec 8) (le : CC.TempEnv) : CC.TempEnv :=
  CC.PTree.set ___a64_mwg_tag__1 (CC.Val.Vint (tag.setWidth 32))
    (CC.PTree.set _t'545 (CC.Val.Vint (tag.setWidth 32))
      (CC.PTree.set _t'545 (CC.Val.Vint (tag.setWidth 32))
        (CC.PTree.set _t'13641 (CC.Val.Vint (tag.setWidth 32))
          (CC.PTree.set _t'13640 (CC.Val.Vptr cell 0)
            (CC.PTree.set ___a64_l_reg__70 (CC.Val.Vlong (19#64)) le)))))

noncomputable def resultEnv {m : CC.Mem} (tagCells : Cells true m) (tag : BitVec 8) (le : CC.TempEnv) : CC.TempEnv :=
  resultTemps (tagCells.block ⟨19,by decide⟩) tag le

private theorem execute_bound (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,tableTy))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (.Vptr cell 0))
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint (tag.setWidth 32)))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 21 (.State procedure reader k e le memory)
      (.State procedure .Sskip k e (resultTemps cell tag le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp only [reader,reader_source,selected,steps,InternalPath,InternalState,CC.doStep,
      reg_value,eq_value,lt_value,pointer_value_bound e memory table cell binding slot,tag_value_bound e memory cell stored,
      cast_byte (tag := tag),cast_uint (tag := tag),cast_tag (tag := tag),temp_value,binop_type,(bools memory).1,(bools memory).2,
      CC.PTree.gss,resultTemps,ite_true,ite_false,Bool.false_eq_true,true_and,and_true,
      CC.E0,CC.Eapp,List.nil_append] <;> trivial

/-- Original selected tag reader consumes the actual slot19 pointer and arbitrary actual byte. -/
theorem execute {m memory : CC.Mem} (tags : Table true m) (tagCells : Cells true m)
    (slot : CC.Mem.load .Mint64 memory tags.block 152 = some (.Vptr (tagCells.block ⟨19,by decide⟩) 0))
    (stored : CC.Mem.load .Mint8unsigned memory (tagCells.block ⟨19,by decide⟩) 0 = some (.Vint (tag.setWidth 32)))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 21 (.State procedure reader k (allocation m).1 le memory)
      (.State procedure .Sskip k (allocation m).1 (resultEnv tagCells tag le) memory) :=
  execute_bound (allocation m).1 memory tags.block (tagCells.block ⟨19,by decide⟩)
    tags.binding slot stored le k

/-- Exactly five actual temporary names change; the original _t545 is assigned twice. -/
theorem temp_frame {m : CC.Mem} (tagCells : Cells true m) (tag : BitVec 8) (le : CC.TempEnv) (id : CC.Ident)
    (h0 : id ≠ ___a64_l_reg__70) (h1 : id ≠ _t'13640) (h2 : id ≠ _t'13641)
    (h3 : id ≠ _t'545) (h4 : id ≠ ___a64_mwg_tag__1) :
    (resultEnv tagCells tag le).get id = le.get id := by
  unfold resultEnv resultTemps
  rw [CC.PTree.gso ___a64_mwg_tag__1 id _ _ (Ne.symm h4),
    CC.PTree.gso _t'545 id _ _ (Ne.symm h3),CC.PTree.gso _t'545 id _ _ (Ne.symm h3),
    CC.PTree.gso _t'13641 id _ _ (Ne.symm h2),CC.PTree.gso _t'13640 id _ _ (Ne.symm h1),
    CC.PTree.gso ___a64_l_reg__70 id _ _ (Ne.symm h0)]

theorem values {m : CC.Mem} (tagCells : Cells true m) (tag : BitVec 8) (le : CC.TempEnv) (wordValue : BitVec 64)
    (word : le.get ___a64_mwg_value__1 = some (.Vlong wordValue)) :
    (resultEnv tagCells tag le).get ___a64_mwg_value__1 = some (.Vlong wordValue) ∧
    (resultEnv tagCells tag le).get ___a64_mwg_tag__1 = some (.Vint (tag.setWidth 32)) := by
  constructor
  · exact (temp_frame tagCells tag le ___a64_mwg_value__1 (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel) (by decide +kernel)).trans word
  · unfold resultEnv resultTemps
    exact CC.PTree.gss _ _ _

/-- Original source-value tag re-read entry/read/leave preserves the entire current heap and caller continuation. -/
theorem advance {m memory : CC.Mem} (tags : Table true m) (tagCells : Cells true m)
    (slot : CC.Mem.load .Mint64 memory tags.block 152 = some (.Vptr (tagCells.block ⟨19,by decide⟩) 0))
    (stored : CC.Mem.load .Mint8unsigned memory (tagCells.block ⟨19,by decide⟩) 0 = some (.Vint (tag.setWidth 32)))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 23 (.State procedure stage k (allocation m).1 le memory)
      (.State procedure after k (allocation m).1 (resultEnv tagCells tag le) memory) := by
  have enter : InternalRun ge 1 (.State procedure stage k (allocation m).1 le memory)
      (.State procedure reader (.Kseq after k) (allocation m).1 le memory) := by
    apply internalRun_of_steps
    all_goals
      simp only [source,steps,InternalPath,InternalState,CC.doStep,CC.E0,CC.Eapp,List.nil_append] <;> trivial
  have run := execute tags tagCells slot stored le (.Kseq after k)
  have leave : InternalRun ge 1
      (.State procedure .Sskip (.Kseq after k) (allocation m).1 (resultEnv tagCells tag le) memory)
      (.State procedure after k (allocation m).1 (resultEnv tagCells tag le) memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  exact enter.trans (run.trans leave)

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriteTag19
