import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPSecondOffsetNumeric
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVGPR

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWord19
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

variable {value : BitVec 64}

private structure Parts where
  rest : CC.Stmt
  afterWord : CC.Stmt
  wordBody : CC.Stmt
  spBranch : CC.Stmt
  otherBranch : CC.Stmt

private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual GPR19 word reader changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPSecondOffsetNumeric.after)) none
    let outer ← peel original ``CC.Stmt.Ssequence 2
    let group ← peel outer[0]! ``CC.Stmt.Sloop 2
    let pair ← peel group[0]! ``CC.Stmt.Ssequence 2
    let word ← peel pair[0]! ``CC.Stmt.Sloop 2
    let body ← peel word[0]! ``CC.Stmt.Ssequence 2
    let tail ← peel body[1]! ``CC.Stmt.Ssequence 2
    let choose ← peel tail[0]! ``CC.Stmt.Sifthenelse 3
    let lt ← peel choose[2]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_gpr19_word
      (← Lean.Meta.mkAppM ``Parts.mk #[outer[1]!,pair[1]!,word[0]!,choose[1]!,lt[2]!])

noncomputable def stage : CC.Stmt := Arm64CiliumCallerMOVSTPSecondOffsetNumeric.after
noncomputable def rest : CC.Stmt := parts.rest
noncomputable def afterWord : CC.Stmt := parts.afterWord
noncomputable def body : CC.Stmt := parts.wordBody
noncomputable def reader : CC.Stmt := .Sloop body .Sbreak
private noncomputable def unionTy : CC.Ty := .Tunion _arm64_sim_gpr CC.noattr
private noncomputable def ptrTy : CC.Ty := CC.tptr unionTy
private noncomputable def tableTy : CC.Ty := CC.tarray ptrTy 31
private noncomputable def reg : CC.Expr := .Etempvar ___a64_l_reg__68 CC.tulong
private noncomputable def address : CC.Expr := .Ebinop .Oadd (.Evar ___a64_cells tableTy)
  (.Ecast reg CC.tuchar) (CC.tptr ptrTy)
noncomputable def pointerExpr : CC.Expr := .Ederef address ptrTy
noncomputable def wordExpr : CC.Expr :=
  .Efield (.Ederef (.Etempvar _t'13646 ptrTy) unionTy) _x CC.tulong
private noncomputable def selected : CC.Stmt := .Ssequence
  (.Ssequence (.Sset _t'13646 pointerExpr)
    (.Ssequence (.Sset _t'13647 wordExpr)
      (.Sset _t'541 (.Ecast (.Etempvar _t'13647 CC.tulong) CC.tulong))))
  (.Sset _t'541 (.Ecast (.Etempvar _t'541 CC.tulong) CC.tulong))

theorem source : stage = .Ssequence (.Sloop (.Ssequence reader afterWord) .Sbreak) rest := rfl
theorem reader_source : body = .Ssequence
    (.Sset ___a64_l_reg__68 (.Ecast (.Econst_int (CC.Integers.Int.repr 19) CC.tuint) CC.tulong))
    (.Ssequence
      (.Sifthenelse (.Ebinop .Oeq reg (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint)
        parts.spBranch
        (.Sifthenelse (.Ebinop .Olt reg (.Econst_int (CC.Integers.Int.repr 31) CC.tuint) CC.tint)
          selected parts.otherBranch))
      (.Sset ___a64_read_value__12 (.Etempvar _t'541 CC.tulong))) := rfl

private theorem address_value_bound (e : CC.Env) (block : CC.Block) (memory : CC.Mem)
    (binding : e.get ___a64_cells = some (block,tableTy))
    (le : CC.TempEnv) (read : le.get ___a64_l_reg__68 = some (.Vlong (19#64))) :
    CC.doEvalExpr ge e le memory address = some (.Vptr block (CC.Integers.Ptrofs.repr 152)) := by
  simp only [address,reg,CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,read]
  rfl

private theorem pointer_value_bound (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_cells = some (table,tableTy))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (.Vptr cell 0))
    (le : CC.TempEnv) (read : le.get ___a64_l_reg__68 = some (.Vlong (19#64))) :
    CC.doEvalExpr ge e le memory pointerExpr = some (.Vptr cell 0) := by
  unfold pointerExpr
  rw [CC.doEvalExpr,address_value_bound e table memory binding le read]
  change CC.Mem.load .Mint64 memory table 152 = _
  exact slot

/-- The original table expression loads the actual slot19 pointer. -/
theorem pointer_value {m memory : CC.Mem} (words : Table false m) (wordCells : Cells false m)
    (slot : CC.Mem.load .Mint64 memory words.block 152 = some (.Vptr (wordCells.block ⟨19,by decide⟩) 0))
    (le : CC.TempEnv) (read : le.get ___a64_l_reg__68 = some (.Vlong (19#64))) :
    CC.doEvalExpr ge (allocation m).1 le memory pointerExpr =
      some (.Vptr (wordCells.block ⟨19,by decide⟩) 0) :=
  pointer_value_bound (allocation m).1 memory words.block (wordCells.block ⟨19,by decide⟩)
    words.binding slot le read

private theorem gpr_layout : Arm64Producer.GprLayout ge :=
  Arm64CiliumCallerMOVGPR.layout

private theorem field_value (block : CC.Block) :
    CC.lvalOfField ge unionTy _x (.Vptr block 0) = some (block,0,.Full) := by
  have names : _arm64_sim_gpr = Arm64Entry._arm64_sim_gpr ∧ _x = Arm64Entry._x := by decide +kernel
  simp only [CC.lvalOfField,unionTy,names.1,names.2,gpr_layout.1,gpr_layout.2]
  rfl

private theorem word_value_bound (e : CC.Env) (memory : CC.Mem) (block : CC.Block)
    (stored : CC.Mem.load .Mint64 memory block 0 = some (.Vlong value))
    (le : CC.TempEnv) (read : le.get _t'13646 = some (.Vptr block 0)) :
    CC.doEvalExpr ge e le memory wordExpr = some (.Vlong value) := by
  have cell : CC.doEvalExpr ge e le memory
      (.Ederef (.Etempvar _t'13646 ptrTy) unionTy) = some (.Vptr block 0) := by
    simp only [CC.doEvalExpr,read]
    rfl
  have cell_type : CC.typeof (.Ederef (.Etempvar _t'13646 ptrTy) unionTy) = unionTy := rfl
  unfold wordExpr
  rw [CC.doEvalExpr,cell,cell_type]
  simp only [field_value]
  change CC.Mem.load .Mint64 memory block 0 = _
  exact stored

/-- The actual exported union field reads the same loaded GPR19 cell. -/
theorem word_value {m memory : CC.Mem} (wordCells : Cells false m)
    (stored : CC.Mem.load .Mint64 memory (wordCells.block ⟨19,by decide⟩) 0 = some (.Vlong value))
    (le : CC.TempEnv) (read : le.get _t'13646 = some (.Vptr (wordCells.block ⟨19,by decide⟩) 0)) :
    CC.doEvalExpr ge (allocation m).1 le memory wordExpr = some (.Vlong value) :=
  word_value_bound (allocation m).1 memory (wordCells.block ⟨19,by decide⟩) stored le read

private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory
      (.Ecast (.Econst_int (CC.Integers.Int.repr 19) CC.tuint) CC.tulong) = some (.Vlong (19#64)) := rfl
private theorem eq_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__68 = some (.Vlong (19#64))) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Oeq reg (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint) = some (.Vint (0#32)) := by
  simp only [reg,CC.doEvalExpr,read]
  rfl
private theorem lt_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__68 = some (.Vlong (19#64))) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Olt reg (.Econst_int (CC.Integers.Int.repr 31) CC.tuint) CC.tint) = some (.Vint (1#32)) := by
  simp only [reg,CC.doEvalExpr,read]
  rfl
private theorem cast_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (.Vlong value)) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id CC.tulong) CC.tulong) = some (.Vlong value) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident) (ty : CC.Ty) :
    CC.doEvalExpr ge e le memory (.Etempvar id ty) = le.get id := rfl
private theorem binop_type (op : CC.Binop) (left right : CC.Expr) (ty : CC.Ty) :
    CC.typeof (.Ebinop op left right ty) = ty := rfl
private theorem bools (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false ∧
    CC.Cop.boolVal (.Vint (1#32)) CC.tint memory = some true := ⟨rfl,rfl⟩

private noncomputable def resultTemps (block : CC.Block) (value : BitVec 64) (le : CC.TempEnv) : CC.TempEnv :=
  CC.PTree.set ___a64_read_value__12 (CC.Val.Vlong value)
    (CC.PTree.set _t'541 (CC.Val.Vlong value)
      (CC.PTree.set _t'541 (CC.Val.Vlong value)
        (CC.PTree.set _t'13647 (CC.Val.Vlong value)
          (CC.PTree.set _t'13646 (CC.Val.Vptr block 0)
            (CC.PTree.set ___a64_l_reg__68 (CC.Val.Vlong (19#64)) le)))))

noncomputable def resultEnv {m : CC.Mem} (wordCells : Cells false m) (value : BitVec 64) (le : CC.TempEnv) : CC.TempEnv :=
  resultTemps (wordCells.block ⟨19,by decide⟩) value le

private theorem execute_bound (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_cells = some (table,tableTy))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (.Vptr cell 0))
    (stored : CC.Mem.load .Mint64 memory cell 0 = some (.Vlong value))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 21 (.State procedure reader k e le memory)
      (.State procedure .Sskip k e (resultTemps cell value le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp only [reader,reader_source,selected,steps,InternalPath,InternalState,CC.doStep,
      reg_value,eq_value,lt_value,pointer_value_bound e memory table cell binding slot,word_value_bound e memory cell stored,
      cast_value (value := value),temp_value,binop_type,(bools memory).1,(bools memory).2,
      CC.PTree.gss,resultTemps,ite_true,ite_false,Bool.false_eq_true,true_and,and_true,
      CC.E0,CC.Eapp,List.nil_append] <;> trivial

/-- The original GPR19 reader consumes the actual slot19 pointer and arbitrary current word. -/
theorem execute {m memory : CC.Mem} (words : Table false m) (wordCells : Cells false m)
    (slot : CC.Mem.load .Mint64 memory words.block 152 = some (.Vptr (wordCells.block ⟨19,by decide⟩) 0))
    (stored : CC.Mem.load .Mint64 memory (wordCells.block ⟨19,by decide⟩) 0 = some (.Vlong value))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 21 (.State procedure reader k (allocation m).1 le memory)
      (.State procedure .Sskip k (allocation m).1 (resultEnv wordCells value le) memory) :=
  execute_bound (allocation m).1 memory words.block (wordCells.block ⟨19,by decide⟩)
    words.binding slot stored le k

/-- Exactly five original temporary names change (the original _t541 is assigned twice). -/
theorem temp_frame {m : CC.Mem} (wordCells : Cells false m) (value : BitVec 64) (le : CC.TempEnv) (id : CC.Ident)
    (h0 : id ≠ ___a64_l_reg__68) (h1 : id ≠ _t'13646) (h2 : id ≠ _t'13647)
    (h3 : id ≠ _t'541) (h4 : id ≠ ___a64_read_value__12) :
    (resultEnv wordCells value le).get id = le.get id := by
  unfold resultEnv resultTemps
  rw [CC.PTree.gso ___a64_read_value__12 id _ _ (Ne.symm h4),
    CC.PTree.gso _t'541 id _ _ (Ne.symm h3),CC.PTree.gso _t'541 id _ _ (Ne.symm h3),
    CC.PTree.gso _t'13647 id _ _ (Ne.symm h2),CC.PTree.gso _t'13646 id _ _ (Ne.symm h1),
    CC.PTree.gso ___a64_l_reg__68 id _ _ (Ne.symm h0)]

/-- Enter the actual next source group after offset24, read its selected GPR19 word, and retain its original continuation. -/
theorem advance {m memory : CC.Mem} (words : Table false m) (wordCells : Cells false m)
    (slot : CC.Mem.load .Mint64 memory words.block 152 = some (.Vptr (wordCells.block ⟨19,by decide⟩) 0))
    (stored : CC.Mem.load .Mint64 memory (wordCells.block ⟨19,by decide⟩) 0 = some (.Vlong value))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 25 (.State procedure stage k (allocation m).1 le memory)
      (.State procedure afterWord (.Kloop1 (.Ssequence reader afterWord) .Sbreak (.Kseq rest k))
        (allocation m).1 (resultEnv wordCells value le) memory) := by
  let groupCont := CC.Cont.Kloop1 (.Ssequence reader afterWord) .Sbreak (.Kseq rest k)
  have enter : InternalRun ge 3 (.State procedure stage k (allocation m).1 le memory)
      (.State procedure reader (.Kseq afterWord groupCont) (allocation m).1 le memory) := by
    apply internalRun_of_steps
    all_goals
      simp only [source,groupCont,steps,InternalPath,InternalState,CC.doStep,CC.E0,CC.Eapp,List.nil_append] <;> trivial
  have wordRun := execute words wordCells slot stored le (.Kseq afterWord groupCont)
  have leave : InternalRun ge 1
      (.State procedure .Sskip (.Kseq afterWord groupCont) (allocation m).1 (resultEnv wordCells value le) memory)
      (.State procedure afterWord groupCont (allocation m).1 (resultEnv wordCells value le) memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  exact enter.trans (wordRun.trans leave)

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWord19
