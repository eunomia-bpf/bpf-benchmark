import KProgFormal.ClightRefinement.Arm64CiliumCallerR30Word
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVAllocation

set_option Elab.async false
set_option maxRecDepth 4096

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVR30Tag
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerEntryScalars (Locals)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

private structure Parts where
  after : CC.Stmt
  tagBody : CC.Stmt
  spBranch : CC.Stmt
  otherBranch : CC.Stmt

private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual R30 tag reader changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerR30Word.afterWord)) none
    let outer ← peel original ``CC.Stmt.Ssequence 2
    let loop ← peel outer[0]! ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let tail ← peel body[1]! ``CC.Stmt.Ssequence 2
    let choose ← peel tail[0]! ``CC.Stmt.Sifthenelse 3
    let lt ← peel choose[2]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_r30_tag
      (← Lean.Meta.mkAppM ``Parts.mk #[outer[1]!,loop[0]!,choose[1]!,lt[2]!])

noncomputable def stage : CC.Stmt := Arm64CiliumCallerR30Word.afterWord
noncomputable def after : CC.Stmt := parts.after
noncomputable def body : CC.Stmt := parts.tagBody
noncomputable def reader : CC.Stmt := .Sloop body .Sbreak
private noncomputable def ptrTy : CC.Ty := CC.tptr CC.tuchar
private noncomputable def tableTy : CC.Ty := CC.tarray ptrTy 31
private noncomputable def reg : CC.Expr := .Etempvar ___a64_l_reg__5 CC.tulong
private noncomputable def address : CC.Expr := .Ebinop .Oadd (.Evar ___a64_tag_cells tableTy)
  (.Ecast reg CC.tuchar) (CC.tptr ptrTy)
noncomputable def pointerExpr : CC.Expr := .Ederef address ptrTy
noncomputable def tagExpr : CC.Expr := .Ederef (.Etempvar _t'13921 ptrTy) CC.tuchar
private noncomputable def selected : CC.Stmt := .Ssequence
  (.Ssequence (.Sset _t'13921 pointerExpr)
    (.Ssequence (.Sset _t'13922 tagExpr)
      (.Sset _t'155 (.Ecast (.Etempvar _t'13922 CC.tuchar) CC.tuint))))
  (.Sset _t'155 (.Ecast (.Etempvar _t'155 CC.tuint) CC.tuint))

theorem source : stage = .Ssequence reader after := rfl
theorem reader_source : body = .Ssequence
    (.Sset ___a64_l_reg__5 (.Ecast (.Econst_int (CC.Integers.Int.repr 30) CC.tuint) CC.tulong))
    (.Ssequence
      (.Sifthenelse (.Ebinop .Oeq reg (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint)
        parts.spBranch
        (.Sifthenelse (.Ebinop .Olt reg (.Econst_int (CC.Integers.Int.repr 31) CC.tuint) CC.tint)
          selected parts.otherBranch))
      (.Sset ___a64_read_tag__1 (.Ecast (.Etempvar _t'155 CC.tuint) CC.tuchar))) := rfl

private theorem address_value_at (world : CC.CGenv) (e : CC.Env) (memory : CC.Mem)
    (block : CC.Block) (binding : e.get ___a64_tag_cells = some (block,tableTy))
    (le : CC.TempEnv) (read : le.get ___a64_l_reg__5 = some (.Vlong (30#64))) :
    CC.doEvalExpr world e le memory address =
      some (.Vptr block (CC.Integers.Ptrofs.repr 240)) := by
  simp only [address,reg,CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,read]
  rfl

private theorem address_value {m memory : CC.Mem} (tags : Table true m)
    (le : CC.TempEnv) (read : le.get ___a64_l_reg__5 = some (.Vlong (30#64))) :
    CC.doEvalExpr ge (allocation m).1 le memory address =
      some (.Vptr tags.block (CC.Integers.Ptrofs.repr 240)) :=
  address_value_at ge (allocation m).1 memory tags.block tags.binding le read

/-- The original tag table expression loads the actual slot30 pointer. -/
theorem pointer_value {m memory : CC.Mem} (tags : Table true m) (tagCells : Cells true m)
    (slot : CC.Mem.load .Mint64 memory tags.block 240 = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0))
    (le : CC.TempEnv) (read : le.get ___a64_l_reg__5 = some (.Vlong (30#64))) :
    CC.doEvalExpr ge (allocation m).1 le memory pointerExpr =
      some (.Vptr (tagCells.block ⟨30,by decide⟩) 0) := by
  unfold pointerExpr
  rw [CC.doEvalExpr,address_value tags le read]
  change CC.Mem.load .Mint64 memory tags.block 240 = _
  exact slot

/-- The original byte dereference reads RETURN tag10 from the same actual cell. -/
theorem tag_value {m memory : CC.Mem} (tagCells : Cells true m)
    (stored : CC.Mem.load .Mint8unsigned memory (tagCells.block ⟨30,by decide⟩) 0 = some (.Vint (10#32)))
    (le : CC.TempEnv) (read : le.get _t'13921 = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0)) :
    CC.doEvalExpr ge (allocation m).1 le memory tagExpr = some (.Vint (10#32)) := by
  simp only [tagExpr,CC.doEvalExpr,read]
  change CC.Mem.load .Mint8unsigned memory (tagCells.block ⟨30,by decide⟩) 0 = _
  exact stored

private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory
      (.Ecast (.Econst_int (CC.Integers.Int.repr 30) CC.tuint) CC.tulong) = some (.Vlong (30#64)) := rfl
private theorem eq_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__5 = some (.Vlong (30#64))) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Oeq reg (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint) = some (.Vint (0#32)) := by
  simp only [reg,CC.doEvalExpr,read]
  rfl
private theorem lt_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__5 = some (.Vlong (30#64))) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Olt reg (.Econst_int (CC.Integers.Int.repr 31) CC.tuint) CC.tint) = some (.Vint (1#32)) := by
  simp only [reg,CC.doEvalExpr,read]
  rfl
private theorem cast_byte (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (.Vint (10#32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id CC.tuchar) CC.tuint) = some (.Vint (10#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem cast_uint (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (.Vint (10#32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id CC.tuint) CC.tuint) = some (.Vint (10#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem cast_tag (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (.Vint (10#32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id CC.tuint) CC.tuchar) = some (.Vint (10#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident) (ty : CC.Ty) :
    CC.doEvalExpr ge e le memory (.Etempvar id ty) = le.get id := rfl
private theorem binop_type (op : CC.Binop) (left right : CC.Expr) (ty : CC.Ty) :
    CC.typeof (.Ebinop op left right ty) = ty := rfl
private theorem bools (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false ∧
    CC.Cop.boolVal (.Vint (1#32)) CC.tint memory = some true := ⟨rfl,rfl⟩

noncomputable def resultEnv {m : CC.Mem} (tagCells : Cells true m) (le : CC.TempEnv) : CC.TempEnv :=
  CC.PTree.set ___a64_read_tag__1 (CC.Val.Vint (10#32))
    (CC.PTree.set _t'155 (CC.Val.Vint (10#32))
      (CC.PTree.set _t'155 (CC.Val.Vint (10#32))
        (CC.PTree.set _t'13922 (CC.Val.Vint (10#32))
          (CC.PTree.set _t'13921 (CC.Val.Vptr (tagCells.block ⟨30,by decide⟩) 0)
            (CC.PTree.set ___a64_l_reg__5 (CC.Val.Vlong (30#64)) le)))))

private theorem execute_at {m : CC.Mem} (tagCells : Cells true m)
    (e : CC.Env) (memory : CC.Mem)
    (pointer : ∀ temps,temps.get ___a64_l_reg__5 = some (.Vlong (30#64)) →
      CC.doEvalExpr ge e temps memory pointerExpr = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0))
    (tag : ∀ temps,temps.get _t'13921 = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0) →
      CC.doEvalExpr ge e temps memory tagExpr = some (.Vint (10#32)))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 21 (.State procedure reader k e le memory)
      (.State procedure .Sskip k e (resultEnv tagCells le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp only [reader,reader_source,selected,steps,InternalPath,InternalState,CC.doStep,
      reg_value,eq_value,lt_value,pointer,tag,
      cast_byte,cast_uint,cast_tag,temp_value,binop_type,(bools memory).1,(bools memory).2,
      CC.PTree.gss,resultEnv,ite_true,ite_false,Bool.false_eq_true,true_and,and_true,
      CC.E0,CC.Eapp,List.nil_append] <;> trivial

/-- Original selected tag reader consumes the actual slot30 pointer and tag10 byte. -/
theorem execute {m memory : CC.Mem} (tags : Table true m) (tagCells : Cells true m)
    (slot : CC.Mem.load .Mint64 memory tags.block 240 = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0))
    (stored : CC.Mem.load .Mint8unsigned memory (tagCells.block ⟨30,by decide⟩) 0 = some (.Vint (10#32)))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 21 (.State procedure reader k (allocation m).1 le memory)
      (.State procedure .Sskip k (allocation m).1 (resultEnv tagCells le) memory) := by
  exact execute_at tagCells (allocation m).1 memory
    (pointer_value tags tagCells slot) (tag_value tagCells stored) le k

/-- Only the actual SP store transports real reached tag observations through its other-block frame. -/
theorem after_sp {m before : CC.Mem} {header : Header m} {sources : Sources m} {scalars : Locals m}
    (written : Arm64CiliumCallerSPWriteMemory.Store (before := before) header sources scalars)
    (tags : Table true m) (tagCells : Cells true m)
    (slot : CC.Mem.load .Mint64 before tags.block 240 = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0))
    (stored : CC.Mem.load .Mint8unsigned before (tagCells.block ⟨30,by decide⟩) 0 = some (.Vint (10#32)))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 21 (.State procedure reader k (allocation m).1 le written.after)
      (.State procedure .Sskip k (allocation m).1 (resultEnv tagCells le) written.after) := by
  have tableDifferent : tags.block ≠ scalars.block 0 :=
    (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _ tags.binding (scalars.binding 0)
      (by decide +kernel : Arm64CiliumCallerTables.tableName true ≠ Arm64CiliumCallerEntryScalars.name 0)
  have cellDifferent : tagCells.block ⟨30,by decide⟩ ≠ scalars.block 0 :=
    (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _ (tagCells.binding ⟨30,by decide⟩) (scalars.binding 0)
      (by decide +kernel : Arm64CiliumCallerInitializers.name true ⟨30,by decide⟩ ≠ Arm64CiliumCallerEntryScalars.name 0)
  exact execute tags tagCells
    ((written.otherBlocks _ tableDifferent .Mint64 240).trans slot)
    ((written.otherBlocks _ cellDifferent .Mint8unsigned 0).trans stored) le k

/-- Exactly five actual temporary names change; the original _t155 is assigned twice. -/
theorem temp_frame {m : CC.Mem} (tagCells : Cells true m) (le : CC.TempEnv) (id : CC.Ident)
    (h0 : id ≠ ___a64_l_reg__5) (h1 : id ≠ _t'13921) (h2 : id ≠ _t'13922)
    (h3 : id ≠ _t'155) (h4 : id ≠ ___a64_read_tag__1) :
    (resultEnv tagCells le).get id = le.get id := by
  unfold resultEnv
  rw [CC.PTree.gso ___a64_read_tag__1 id _ _ (Ne.symm h4),
    CC.PTree.gso _t'155 id _ _ (Ne.symm h3),CC.PTree.gso _t'155 id _ _ (Ne.symm h3),
    CC.PTree.gso _t'13922 id _ _ (Ne.symm h2),CC.PTree.gso _t'13921 id _ _ (Ne.symm h1),
    CC.PTree.gso ___a64_l_reg__5 id _ _ (Ne.symm h0)]

theorem values {m : CC.Mem} (tagCells : Cells true m) (le : CC.TempEnv)
    (word : le.get ___a64_read_value__1 = some (.Vlong (0#64))) :
    (resultEnv tagCells le).get ___a64_read_value__1 = some (.Vlong (0#64)) ∧
    (resultEnv tagCells le).get ___a64_read_tag__1 = some (.Vint (10#32)) := by
  constructor
  · exact (temp_frame tagCells le ___a64_read_value__1 (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel) (by decide +kernel)).trans word
  · unfold resultEnv
    exact CC.PTree.gss _ _ _

/-- Original tag group entry/read/leave preserves the entire current heap and caller continuation. -/
theorem advance {m memory : CC.Mem} (tags : Table true m) (tagCells : Cells true m)
    (slot : CC.Mem.load .Mint64 memory tags.block 240 = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0))
    (stored : CC.Mem.load .Mint8unsigned memory (tagCells.block ⟨30,by decide⟩) 0 = some (.Vint (10#32)))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 23 (.State procedure stage k (allocation m).1 le memory)
      (.State procedure after k (allocation m).1 (resultEnv tagCells le) memory) := by
  have enter : InternalRun ge 1 (.State procedure stage k (allocation m).1 le memory)
      (.State procedure reader (.Kseq after k) (allocation m).1 le memory) := by
    apply internalRun_of_steps
    all_goals
      simp only [source,steps,InternalPath,InternalState,CC.doStep,CC.E0,CC.Eapp,List.nil_append] <;> trivial
  have run := execute tags tagCells slot stored le (.Kseq after k)
  have leave : InternalRun ge 1
      (.State procedure .Sskip (.Kseq after k) (allocation m).1 (resultEnv tagCells le) memory)
      (.State procedure after k (allocation m).1 (resultEnv tagCells le) memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  exact enter.trans (run.trans leave)

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVR30Tag
