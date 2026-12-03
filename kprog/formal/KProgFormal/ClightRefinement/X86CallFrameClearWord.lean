import KProgFormal.ClightRefinement.X86CallFrameStages

noncomputable section
namespace KProgFormal.ClightRefinement.X86CallFrameClearWord

private def primitives : CC.Stmt → List CC.Stmt
  | .Ssequence first rest => primitives first ++ primitives rest
  | .Sloop body _ => primitives body
  | .Sbreak => []
  | other => [other]
private def commands (slot : Fin 6) : List CC.Stmt := primitives (X86CallFrameStages.clear slot)
private theorem nine (slot : Fin 6) : (commands slot).length = 9 := by
  have alternatives : ∀ i : Fin 6, i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 := by decide +kernel
  rcases alternatives slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl
private def command (slot : Fin 6) (i : Fin 9) : CC.Stmt :=
  (commands slot)[i.val]'(by rw [nine]; exact i.isLt)
private theorem cases6 : ∀ i : Fin 6, i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 := by decide +kernel
private def setIdent : CC.Stmt → Option CC.Ident
  | .Sset id _ => some id
  | .Sbuiltin (some id) _ _ _ => some id
  | _ => none
private def ident (slot : Fin 6) (index : Fin 9)
    (present : (setIdent (command slot index)).isSome) : CC.Ident :=
  (setIdent (command slot index)).get present

def readIdent (slot : Fin 6) : CC.Ident := ident slot 0 (by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl)
def wordIdent (slot : Fin 6) : CC.Ident := ident slot 1 (by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl)
def valueIdent (slot : Fin 6) : CC.Ident := ident slot 2 (by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl)
def writeIdent (slot : Fin 6) : CC.Ident := ident slot 5 (by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl)
def pointerIdent (slot : Fin 6) : CC.Ident := ident slot 7 (by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl)
def load (slot : Fin 6) : CC.Stmt := command slot 1
def store (slot : Fin 6) : CC.Stmt := command slot 6
def clearPointer (slot : Fin 6) : CC.Stmt := command slot 8
private def wordTy : CC.Ty := CC.tptr (CC.tvolatile CC.tulong)
private def pointerTy : CC.Ty := CC.tptr (CC.tvolatile (CC.tptr CC.tvoid))
private def wordAddress (slot : Fin 6) (id : CC.Ident) : CC.Expr :=
  .Eaddrof (.Ederef (.Ebinop .Oadd (.Etempvar id wordTy)
    (.Ebinop .Oshr (.Econst_int (CC.Integers.Int.repr slot.val) CC.tint)
      (.Econst_int (CC.Integers.Int.repr 4) CC.tint) CC.tint) wordTy)
    (CC.tvolatile CC.tulong)) wordTy
private def pointerAddress (slot : Fin 6) : CC.Expr :=
  .Eaddrof (.Ederef (.Etempvar (pointerIdent slot) pointerTy)
    (CC.tvolatile (CC.tptr CC.tvoid))) pointerTy

/-- The original two loops retain their nesting and all nine primitive commands. -/
theorem source (slot : Fin 6) : X86CallFrameStages.clear slot =
    .Sloop (.Ssequence
      (.Sloop (.Ssequence (.Ssequence (.Ssequence (command slot 0) (command slot 1)) (command slot 2))
        (.Ssequence (command slot 3) (.Ssequence (command slot 4)
          (.Ssequence (command slot 5) (command slot 6))))) .Sbreak)
      (.Ssequence (command slot 7) (command slot 8))) .Sbreak := by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

theorem load_source (slot : Fin 6) : load slot =
    .Sbuiltin (some (wordIdent slot)) (.EF_vload .Mint64) [wordTy] [wordAddress slot (readIdent slot)] := by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

theorem store_source (slot : Fin 6) : store slot =
    .Sbuiltin none (.EF_vstore .Mint64) [wordTy,CC.tvolatile CC.tulong]
      [wordAddress slot (writeIdent slot),.Etempvar (valueIdent slot) CC.tulong] := by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

theorem clearPointer_source (slot : Fin 6) : clearPointer slot =
    .Sbuiltin none (.EF_vstore .Mint64) [pointerTy,CC.tvolatile (CC.tptr CC.tvoid)]
      [pointerAddress slot,.Econst_int 0 CC.tint] := by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

private theorem word_address (ge : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (slot : Fin 6) (id : CC.Ident) (block : CC.Block) (offset : CC.Integers.Ptrofs)
    (ptr : le.get id = some (.Vptr block offset)) :
    CC.doEvalExpr ge e le m (wordAddress slot id) = some (.Vptr block offset) := by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl
  all_goals simp only [wordAddress,wordTy,CC.doEvalExpr,CC.doEvalLvalue,ptr]
  all_goals change some (CC.Val.Vptr block (offset + 0)) = _
  all_goals exact congrArg (fun n => some (CC.Val.Vptr block n)) (BitVec.add_zero offset)

/-- A shared tag-word read is the exported volatile builtin on a nonvolatile block. -/
theorem load_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (m : CC.Mem) (k : CC.Cont) (slot : Fin 6) (block : CC.Block) (offset : CC.Integers.Ptrofs)
    (word : BitVec 64) (ptr : le.get (readIdent slot) = some (.Vptr block offset))
    (nonvolatile : ge.genv_genv.toSenv.block_is_volatile block = false)
    (read : CC.Mem.load .Mint64 m block (CC.Integers.Ptrofs.unsigned offset) = some (.Vlong word)) :
    CC.Step2 ge (.State function (load slot) k e le m) CC.E0
      (.State function .Sskip k e (le.set (wordIdent slot) (.Vlong word)) m) := by
  rw [load_source]
  apply CC.Step.builtin (vargs := [.Vptr block offset]) (vres := .Vlong word)
  · apply CC.doEvalExprlist_sound
    simp only [CC.doEvalExprlist,word_address ge e le m slot (readIdent slot) block offset ptr]
    rfl
  · exact CC.VolatileLoadSem.intro _ _ _ _ _ _ (.nonvol _ _ _ _ _ nonvolatile read)

/-- The word store preserves the exact updated numeric word supplied by the source. -/
theorem store_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (before after : CC.Mem) (k : CC.Cont) (slot : Fin 6) (block : CC.Block) (offset : CC.Integers.Ptrofs)
    (word : BitVec 64) (ptr : le.get (writeIdent slot) = some (.Vptr block offset))
    (value : le.get (valueIdent slot) = some (.Vlong word))
    (nonvolatile : ge.genv_genv.toSenv.block_is_volatile block = false)
    (written : CC.Mem.store .Mint64 before block (CC.Integers.Ptrofs.unsigned offset) (.Vlong word) = some after) :
    CC.Step2 ge (.State function (store slot) k e le before) CC.E0
      (.State function .Sskip k e le after) := by
  rw [store_source]
  apply CC.Step.builtin (vargs := [.Vptr block offset,.Vlong word]) (vres := .Vundef)
  · apply CC.doEvalExprlist_sound
    simp only [CC.doEvalExprlist,word_address ge e le before slot (writeIdent slot) block offset ptr,
      CC.doEvalExpr,value]
    rfl
  · exact CC.VolatileStoreSem.intro _ _ _ _ _ _ _ (.nonvol _ _ _ _ _ _ nonvolatile written)

/-- The pointer clearing builtin stores the original null pointer with Mint64. -/
theorem clearPointer_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (before after : CC.Mem) (k : CC.Cont) (slot : Fin 6) (block : CC.Block) (offset : CC.Integers.Ptrofs)
    (ptr : le.get (pointerIdent slot) = some (.Vptr block offset))
    (nonvolatile : ge.genv_genv.toSenv.block_is_volatile block = false)
    (written : CC.Mem.store .Mint64 before block (CC.Integers.Ptrofs.unsigned offset) (.Vlong (0#64)) = some after) :
    CC.Step2 ge (.State function (clearPointer slot) k e le before) CC.E0
      (.State function .Sskip k e le after) := by
  rw [clearPointer_source]
  apply CC.Step.builtin (vargs := [.Vptr block offset,.Vlong (0#64)]) (vres := .Vundef)
  · apply CC.doEvalExprlist_sound
    simp only [CC.doEvalExprlist,pointerAddress,pointerTy,CC.doEvalExpr,CC.doEvalLvalue,ptr]
    rfl
  · exact CC.VolatileStoreSem.intro _ _ _ _ _ _ _ (.nonvol _ _ _ _ _ _ nonvolatile written)


/-- The numeric assignments copied from the original clearing loop. -/
def copyWord (slot : Fin 6) : CC.Stmt := command slot 2
def maskWord (slot : Fin 6) : CC.Stmt := command slot 3
def insertZero (slot : Fin 6) : CC.Stmt := command slot 4

def clearedWord (slot : Fin 6) (word : BitVec 64) : BitVec 64 :=
  word &&& ~~~((15#64) <<< (4 * slot.val))

private def shiftExpr (slot : Fin 6) : CC.Expr :=
  .Ebinop .Omul
    (.Ebinop .Oand (.Econst_int (CC.Integers.Int.repr slot.val) CC.tint)
      (.Econst_int (CC.Integers.Int.repr 15) CC.tuint) CC.tuint)
    (.Econst_int (CC.Integers.Int.repr 4) CC.tuint) CC.tuint

private theorem numeric_source (slot : Fin 6) :
    copyWord slot = .Sset (valueIdent slot) (.Etempvar (wordIdent slot) (CC.tvolatile CC.tulong)) ∧
    maskWord slot = .Sset (valueIdent slot)
      (.Ebinop .Oand (.Etempvar (valueIdent slot) CC.tulong)
        (.Eunop .Onotint (.Ebinop .Oshl (.Econst_long (CC.Integers.Int64.repr 15) CC.tulong)
          (shiftExpr slot) CC.tulong) CC.tulong) CC.tulong) ∧
    insertZero slot = .Sset (valueIdent slot)
      (.Ebinop .Oor (.Etempvar (valueIdent slot) CC.tulong)
        (.Ebinop .Oshl (.Ecast
          (.Ebinop .Oand (.Econst_int 0 CC.tuint)
            (.Econst_int (CC.Integers.Int.repr 15) CC.tuint) CC.tuint) CC.tulong)
          (shiftExpr slot) CC.tulong) CC.tulong) := by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> exact ⟨rfl,rfl,rfl⟩

/-- The volatile read result becomes the source's numeric working word. -/
theorem copyWord_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (memory : CC.Mem) (k : CC.Cont) (slot : Fin 6) (word : BitVec 64)
    (read : le.get (wordIdent slot) = some (.Vlong word)) :
    InternalRun ge 1 (.State function (copyWord slot) k e le memory)
      (.State function .Sskip k e (le.set (valueIdent slot) (.Vlong word)) memory) := by
  rw [(numeric_source slot).1]
  apply internalRun_of_steps
  all_goals simp only [steps,InternalPath,InternalState,CC.doStep,CC.doEvalExpr,read,
    CC.E0,CC.Eapp,true_and,List.nil_append]

/-- The source mask clears exactly the selected four-bit tag in the working word. -/
theorem maskWord_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (memory : CC.Mem) (k : CC.Cont) (slot : Fin 6) (word : BitVec 64)
    (read : le.get (valueIdent slot) = some (.Vlong word)) :
    InternalRun ge 1 (.State function (maskWord slot) k e le memory)
      (.State function .Sskip k e (le.set (valueIdent slot) (.Vlong (clearedWord slot word))) memory) := by
  rw [(numeric_source slot).2.1]
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl
  all_goals apply internalRun_of_steps
  all_goals simp +decide [steps,InternalPath,InternalState,CC.doStep,CC.doEvalExpr,CC.typeof,
    read,shiftExpr,clearedWord,CC.Cop.semBinaryOperation,CC.Cop.semUnaryOperation,
    CC.Cop.semAnd,CC.Cop.semShl,CC.Cop.semShift,CC.Cop.semMul,CC.Cop.semNotint,
    CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,CC.Cop.classifyShift,
    CC.Cop.classifyNotint,CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,
    CC.typeconv,CC.removeAttributes,CC.tattr,
    CC.tint,CC.tuint,CC.tulong,CC.E0,CC.Eapp]
  all_goals rfl

/-- Inserting the source's zero tag leaves the masked numeric word unchanged. -/
theorem insertZero_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (memory : CC.Mem) (k : CC.Cont) (slot : Fin 6) (word : BitVec 64)
    (read : le.get (valueIdent slot) = some (.Vlong word)) :
    InternalRun ge 1 (.State function (insertZero slot) k e le memory)
      (.State function .Sskip k e (le.set (valueIdent slot) (.Vlong word)) memory) := by
  rw [(numeric_source slot).2.2]
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl
  all_goals apply internalRun_of_steps
  all_goals simp +decide [steps,InternalPath,InternalState,CC.doStep,CC.doEvalExpr,CC.typeof,
    read,shiftExpr,CC.Cop.semBinaryOperation,CC.Cop.semOr,CC.Cop.semAnd,CC.Cop.semShl,CC.Cop.semShift,CC.Cop.semMul,
    CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,CC.Cop.classifyShift,
    CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,CC.Cop.castIntLong,
    CC.typeconv,CC.removeAttributes,CC.tattr,CC.tint,CC.tuint,CC.tulong,
    CC.Integers.Int64.or,CC.Integers.MI.or,CC.E0,CC.Eapp]
  all_goals change le.set _ (.Vlong (word ||| (0#64))) = _
  all_goals rw [BitVec.or_zero]

/-- Original pointer-reading assignments retain their source-specific temporary names. -/
def readWordPointer (slot : Fin 6) : CC.Stmt := command slot 0
def writeWordPointer (slot : Fin 6) : CC.Stmt := command slot 5
def readPointer (slot : Fin 6) : CC.Stmt := command slot 7

private def bindingsTy : CC.Ty := .Tstruct X86_program_profile_bpf._x86_sim_inline_bindings CC.noattr
private def valueTy : CC.Ty := .Tstruct X86_program_profile_bpf._x86_sim_inline_value CC.noattr
private def bindingExpr : CC.Expr :=
  .Ederef (.Etempvar X86_program_profile_bpf.___x86_bind (CC.tptr bindingsTy)) bindingsTy
private def tagwordExpr : CC.Expr := .Efield bindingExpr X86_program_profile_bpf._tagw wordTy
private def pointerExpr (slot : Fin 6) : CC.Expr :=
  .Efield (.Ederef (.Ebinop .Oadd
    (.Efield bindingExpr X86_program_profile_bpf._values (CC.tarray valueTy 6))
    (.Econst_int (CC.Integers.Int.repr slot.val) CC.tint) (CC.tptr valueTy)) valueTy)
    X86_program_profile_bpf._pointer pointerTy

private theorem pointer_source (slot : Fin 6) :
    readWordPointer slot = .Sset (readIdent slot) tagwordExpr ∧
    writeWordPointer slot = .Sset (writeIdent slot) tagwordExpr ∧
    readPointer slot = .Sset (pointerIdent slot) (pointerExpr slot) := by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> exact ⟨rfl,rfl,rfl⟩

private def cachePart (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source (some (← Lean.Elab.Tactic.getMainTarget))
  Lean.Elab.Term.synthesizeSyntheticMVarsNoPostponing
  Lean.Elab.Tactic.closeMainGoal `clear_boundary_part
    (← Lean.Meta.withTransparency .all (Lean.Meta.whnf (← Lean.instantiateMVars term)))
private def bindingMembers : List CC.Member := by
  run_tac cachePart (← `(X86ShiftLeftCarry.bindingsRecord.co_members))

theorem tagword_offset (ce : CC.CompositeEnv)
    (layout : ce.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord) :
    CC.fieldOffset ce X86_program_profile_bpf._tagw X86ShiftLeftCarry.bindingsRecord.co_members = .OK (64,.Full) := by
  have aligned : X86ShiftLeftCarry.valueRecord.co_alignof = 8 := rfl
  change CC.fieldOffset ce X86_program_profile_bpf._tagw bindingMembers = _
  simp +decide [bindingMembers,CC.fieldOffset,CC.fieldOffsetRec,CC.layoutField,
    CC.nextField,CC.bitalignof,CC.bitsizeof,CC.alignof,CC.sizeof,CC.alignAttr,
    CC.Ty.attr,CC.align,CC.zdiv,CC.tptr,CC.tarray,CC.noattr,layout,aligned]

theorem pointer_offset (ce : CC.CompositeEnv) :
    CC.fieldOffset ce X86_program_profile_bpf._pointer X86ShiftLeftCarry.valueRecord.co_members = .OK (0,.Full) := by
  change CC.fieldOffset ce X86_program_profile_bpf._pointer
    [.Member_plain X86_program_profile_bpf._pointer (CC.tptr (CC.tvolatile (CC.tptr CC.tvoid)))] = _
  simp +decide [CC.fieldOffset,CC.fieldOffsetRec,CC.layoutField,CC.bitalignof,
    CC.alignof,CC.alignAttr,CC.Ty.attr,CC.align,CC.zdiv,CC.tptr,CC.noattr]

theorem values_offset (ce : CC.CompositeEnv)
    (layout : ce.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord) :
    CC.fieldOffset ce X86_program_profile_bpf._values X86ShiftLeftCarry.bindingsRecord.co_members = .OK (16,.Full) := by
  have aligned : X86ShiftLeftCarry.valueRecord.co_alignof = 8 := rfl
  change CC.fieldOffset ce X86_program_profile_bpf._values bindingMembers = _
  simp +decide [bindingMembers,CC.fieldOffset,CC.fieldOffsetRec,CC.layoutField,
    CC.nextField,CC.bitalignof,CC.bitsizeof,CC.alignof,CC.sizeof,CC.alignAttr,
    CC.Ty.attr,CC.align,CC.zdiv,CC.tptr,CC.tarray,CC.noattr,layout,aligned]


private theorem tagword_eval (ge : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (binding block : CC.Block) (offset : CC.Integers.Ptrofs)
    (bindings : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_bindings = some X86ShiftLeftCarry.bindingsRecord)
    (values : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (read : CC.Mem.load CC.Mptr memory binding 64 = some (.Vptr block offset)) :
    CC.doEvalExpr ge e le memory tagwordExpr = some (.Vptr block offset) := by
  have address : CC.lvalOfField ge bindingsTy X86_program_profile_bpf._tagw (.Vptr binding 0) =
      some (binding,64,.Full) := by
    simp only [bindingsTy,CC.lvalOfField,bindings,tagword_offset _ values]
    rfl
  dsimp only [bindingsTy] at address
  simp only [tagwordExpr,bindingExpr,CC.doEvalExpr,bindingRead,address,
    CC.doDerefLoc,CC.typeof,bindingsTy,wordTy,CC.tptr,CC.accessMode,CC.Mem.loadv]
  exact read

/-- The source reads the shared tag-word pointer at binding byte 64 before loading it. -/
theorem readWordPointer_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (memory : CC.Mem) (k : CC.Cont) (slot : Fin 6) (binding block : CC.Block) (offset : CC.Integers.Ptrofs)
    (bindings : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_bindings = some X86ShiftLeftCarry.bindingsRecord)
    (values : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (read : CC.Mem.load CC.Mptr memory binding 64 = some (.Vptr block offset)) :
    InternalRun ge 1 (.State function (readWordPointer slot) k e le memory)
      (.State function .Sskip k e (le.set (readIdent slot) (.Vptr block offset)) memory) := by
  rw [(pointer_source slot).1]
  have evaluated := tagword_eval ge e le memory binding block offset bindings values bindingRead read
  apply internalRun_of_steps
  all_goals simp only [steps,InternalPath,InternalState,CC.doStep,evaluated,
    CC.E0,CC.Eapp,true_and,List.nil_append]

/-- The source rereads the same binding field before the shared word store. -/
theorem writeWordPointer_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (memory : CC.Mem) (k : CC.Cont) (slot : Fin 6) (binding block : CC.Block) (offset : CC.Integers.Ptrofs)
    (bindings : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_bindings = some X86ShiftLeftCarry.bindingsRecord)
    (values : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (read : CC.Mem.load CC.Mptr memory binding 64 = some (.Vptr block offset)) :
    InternalRun ge 1 (.State function (writeWordPointer slot) k e le memory)
      (.State function .Sskip k e (le.set (writeIdent slot) (.Vptr block offset)) memory) := by
  rw [(pointer_source slot).2.1]
  have evaluated := tagword_eval ge e le memory binding block offset bindings values bindingRead read
  apply internalRun_of_steps
  all_goals simp only [steps,InternalPath,InternalState,CC.doStep,evaluated,
    CC.E0,CC.Eapp,true_and,List.nil_append]


/-- Byte address of the selected pointer in the six-entry binding array. -/
def pointerOffset (slot : Fin 6) : CC.Integers.Ptrofs :=
  CC.Integers.Ptrofs.add 16
    (CC.Integers.Ptrofs.mul (CC.Integers.Ptrofs.repr 8)
      (CC.Integers.Ptrofs.of_ints (CC.Integers.Int.repr slot.val)))

theorem pointer_offset_exact : ∀ slot : Fin 6,
    pointerOffset slot = CC.Integers.Ptrofs.repr (16 + 8 * (slot.val : Int)) := by decide +kernel

/-- The source reads the selected pointer field at byte 16 + 8*slot. -/
theorem readPointer_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (memory : CC.Mem) (k : CC.Cont) (slot : Fin 6) (binding block : CC.Block) (offset : CC.Integers.Ptrofs)
    (bindings : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_bindings = some X86ShiftLeftCarry.bindingsRecord)
    (values : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (read : CC.Mem.load CC.Mptr memory binding (CC.Integers.Ptrofs.unsigned (pointerOffset slot)) =
      some (.Vptr block offset)) :
    InternalRun ge 1 (.State function (readPointer slot) k e le memory)
      (.State function .Sskip k e (le.set (pointerIdent slot) (.Vptr block offset)) memory) := by
  have valuesField : CC.lvalOfField ge bindingsTy X86_program_profile_bpf._values (.Vptr binding 0) =
      some (binding,16,.Full) := by
    simp only [bindingsTy,CC.lvalOfField,bindings,values_offset _ values]
    rfl
  have pointerField : CC.lvalOfField ge valueTy X86_program_profile_bpf._pointer (.Vptr binding (pointerOffset slot)) =
      some (binding,pointerOffset slot,.Full) := by
    simp only [valueTy,CC.lvalOfField,values,pointer_offset]
    exact congrArg (fun n => some (binding,n,CC.Bitfield.Full)) (BitVec.add_zero (pointerOffset slot))
  dsimp only [bindingsTy] at valuesField
  dsimp only [valueTy,pointerOffset] at pointerField
  have size : X86ShiftLeftCarry.valueRecord.co_sizeof = 8 := rfl
  dsimp only [pointerOffset] at read
  rw [(pointer_source slot).2.2]
  apply internalRun_of_steps
  all_goals simp only [steps,InternalPath,InternalState,CC.doStep,pointerExpr,bindingExpr,
    CC.doEvalExpr,CC.doDerefLoc,CC.typeof,bindingRead,
    valuesField,pointerField,bindingsTy,valueTy,pointerTy,CC.accessMode,CC.Mem.loadv,read,size,
    CC.Cop.semBinaryOperation,CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semAddPtrInt,CC.Cop.ptrofsOfInt,
    CC.typeconv,CC.removeAttributes,CC.tattr,CC.tptr,CC.tarray,CC.tint,CC.sizeof,values,
    CC.E0,CC.Eapp,true_and,List.nil_append]
  all_goals rfl

/-- Temporaries after all seven commands in the shared-word loop. -/
def wordTemps (le : CC.TempEnv) (slot : Fin 6) (block : CC.Block)
    (offset : CC.Integers.Ptrofs) (word : BitVec 64) : CC.TempEnv :=
  (((((le.set (readIdent slot) (.Vptr block offset)).set (wordIdent slot) (.Vlong word)).set
    (valueIdent slot) (.Vlong word)).set (valueIdent slot) (.Vlong (clearedWord slot word))).set
    (valueIdent slot) (.Vlong (clearedWord slot word))).set (writeIdent slot) (.Vptr block offset)

/-- Final temporaries include the pointer read after the shared-word store. -/
def temps (le : CC.TempEnv) (slot : Fin 6) (tagBlock pointerBlock : CC.Block)
    (tagOffset pointerOffset : CC.Integers.Ptrofs) (word : BitVec 64) : CC.TempEnv :=
  (wordTemps le slot tagBlock tagOffset word).set (pointerIdent slot) (.Vptr pointerBlock pointerOffset)

private theorem safe_names : ∀ slot : Fin 6,
    X86_program_profile_bpf.___x86_bind ≠ readIdent slot ∧
    X86_program_profile_bpf.___x86_bind ≠ wordIdent slot ∧
    X86_program_profile_bpf.___x86_bind ≠ valueIdent slot ∧
    X86_program_profile_bpf.___x86_bind ≠ writeIdent slot ∧
    X86_program_profile_bpf.___x86_bind ≠ pointerIdent slot ∧
    valueIdent slot ≠ writeIdent slot ∧
    X86_program_profile_bpf.___x86_sv_sp ≠ readIdent slot ∧
    X86_program_profile_bpf.___x86_sv_sp ≠ wordIdent slot ∧
    X86_program_profile_bpf.___x86_sv_sp ≠ valueIdent slot ∧
    X86_program_profile_bpf.___x86_sv_sp ≠ writeIdent slot ∧
    X86_program_profile_bpf.___x86_sv_sp ≠ pointerIdent slot := by decide +kernel

/-- Binding and raw-SP inputs survive all original clearing temporaries. -/
theorem stable_temps (le : CC.TempEnv) (slot : Fin 6) (tagBlock pointerBlock : CC.Block)
    (tagOffset pointerOffset : CC.Integers.Ptrofs) (word : BitVec 64) :
    (temps le slot tagBlock pointerBlock tagOffset pointerOffset word).get X86_program_profile_bpf.___x86_bind =
      le.get X86_program_profile_bpf.___x86_bind ∧
    (temps le slot tagBlock pointerBlock tagOffset pointerOffset word).get X86_program_profile_bpf.___x86_sv_sp =
      le.get X86_program_profile_bpf.___x86_sv_sp := by
  rcases safe_names slot with ⟨h0,h1,h2,h3,h4,_,h5,h6,h7,h8,h9⟩
  simp only [temps,wordTemps,CC.PTree.gso _ _ _ _ (Ne.symm h0),
    CC.PTree.gso _ _ _ _ (Ne.symm h1),CC.PTree.gso _ _ _ _ (Ne.symm h2),
    CC.PTree.gso _ _ _ _ (Ne.symm h3),CC.PTree.gso _ _ _ _ (Ne.symm h4),
    CC.PTree.gso _ _ _ _ (Ne.symm h5),CC.PTree.gso _ _ _ _ (Ne.symm h6),
    CC.PTree.gso _ _ _ _ (Ne.symm h7),CC.PTree.gso _ _ _ _ (Ne.symm h8),
    CC.PTree.gso _ _ _ _ (Ne.symm h9),and_self]

private def Runs (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (stmt : CC.Stmt)
    (le : CC.TempEnv) (before : CC.Mem) (le' : CC.TempEnv) (after : CC.Mem) : Prop :=
  ∀ k, CC.Star (CC.Step2 ge) (.State function stmt k e le before) CC.E0
    (.State function .Sskip k e le' after)

private theorem sequence_run {ge : CC.CGenv} {function : CC.Function} {e : CC.Env}
    {a b : CC.Stmt} {le mid last : CC.TempEnv} {before middle after : CC.Mem}
    (first : Runs ge function e a le before mid middle)
    (second : Runs ge function e b mid middle last after) :
    Runs ge function e (.Ssequence a b) le before last after := by
  intro k
  have enter : InternalRun ge 1 (.State function (.Ssequence a b) k e le before)
      (.State function a (.Kseq b k) e le before) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have next : InternalRun ge 1 (.State function .Sskip (.Kseq b k) e mid middle)
      (.State function b k e mid middle) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  exact star_trans enter.sound (star_trans (first _) (star_trans next.sound (second k)))

private theorem loop_run {ge : CC.CGenv} {function : CC.Function} {e : CC.Env}
    {body : CC.Stmt} {le last : CC.TempEnv} {before after : CC.Mem}
    (run : Runs ge function e body le before last after) :
    Runs ge function e (.Sloop body .Sbreak) le before last after := by
  intro k
  have enter : InternalRun ge 1 (.State function (.Sloop body .Sbreak) k e le before)
      (.State function body (.Kloop1 body .Sbreak k) e le before) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have leave : InternalRun ge 2 (.State function .Sskip (.Kloop1 body .Sbreak k) e last after)
      (.State function .Sskip k e last after) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))
  exact star_trans enter.sound (star_trans (run _) leave.sound)

/-- Both original nested loops compose the nine commands, including the three
volatile builtins, with the source's exact numeric shared-word update. -/
theorem execute_stores (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (before middle after : CC.Mem) (k : CC.Cont) (slot : Fin 6)
    (binding tagBlock pointerBlock : CC.Block) (tagOffset pointerOffset : CC.Integers.Ptrofs)
    (word : BitVec 64)
    (bindings : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_bindings = some X86ShiftLeftCarry.bindingsRecord)
    (values : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (tagRead : CC.Mem.load CC.Mptr before binding 64 = some (.Vptr tagBlock tagOffset))
    (pointerRead : CC.Mem.load CC.Mptr before binding (CC.Integers.Ptrofs.unsigned (X86CallFrameClearWord.pointerOffset slot)) =
      some (.Vptr pointerBlock pointerOffset))
    (wordRead : CC.Mem.load .Mint64 before tagBlock (CC.Integers.Ptrofs.unsigned tagOffset) = some (.Vlong word))
    (notHeader : tagBlock ≠ binding)
    (tagNonvolatile : ge.genv_genv.toSenv.block_is_volatile tagBlock = false)
    (pointerNonvolatile : ge.genv_genv.toSenv.block_is_volatile pointerBlock = false)
    (tagStored : CC.Mem.store .Mint64 before tagBlock (CC.Integers.Ptrofs.unsigned tagOffset)
      (.Vlong (clearedWord slot word)) = some middle)
    (pointerStored : CC.Mem.store .Mint64 middle pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset)
      (.Vlong (0#64)) = some after) :
    CC.Star (CC.Step2 ge) (.State function (X86CallFrameStages.clear slot) k e le before) CC.E0
      (.State function .Sskip k e (temps le slot tagBlock pointerBlock tagOffset pointerOffset word) after) := by
  let l0 := le.set (readIdent slot) (.Vptr tagBlock tagOffset)
  let l1 := l0.set (wordIdent slot) (.Vlong word)
  let l2 := l1.set (valueIdent slot) (.Vlong word)
  let l3 := l2.set (valueIdent slot) (.Vlong (clearedWord slot word))
  let l4 := l3.set (valueIdent slot) (.Vlong (clearedWord slot word))
  let l5 := l4.set (writeIdent slot) (.Vptr tagBlock tagOffset)
  let l6 := l5.set (pointerIdent slot) (.Vptr pointerBlock pointerOffset)
  rcases safe_names slot with ⟨h0,h1,h2,h3,h4,hvw,h5,h6,h7,h8,h9⟩
  have binding4 : l4.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0) := by
    simp only [l4,l3,l2,l1,l0,CC.PTree.gso _ _ _ _ (Ne.symm h0),
      CC.PTree.gso _ _ _ _ (Ne.symm h1),CC.PTree.gso _ _ _ _ (Ne.symm h2),bindingRead]
  have binding5 : l5.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0) := by
    simp only [l5,CC.PTree.gso _ _ _ _ (Ne.symm h3),binding4]
  have keptPointer := (CC.Mem.load_store_other tagStored CC.Mptr binding
    (CC.Integers.Ptrofs.unsigned (X86CallFrameClearWord.pointerOffset slot)) (.inl (Ne.symm notHeader))).trans pointerRead
  have s0 : Runs ge function e (command slot 0) le before l0 before := by
    intro cont
    exact (readWordPointer_step ge function e le before cont slot binding tagBlock tagOffset
      bindings values bindingRead tagRead).sound
  have s1 : Runs ge function e (command slot 1) l0 before l1 before := by
    intro cont
    exact .step _ _ _ _ _ _ (load_step ge function e l0 before cont slot tagBlock tagOffset word
      (CC.PTree.gss ..) tagNonvolatile wordRead) (.refl _) rfl
  have s2 : Runs ge function e (command slot 2) l1 before l2 before := by
    intro cont
    exact (copyWord_step ge function e l1 before cont slot word (CC.PTree.gss ..)).sound
  have s3 : Runs ge function e (command slot 3) l2 before l3 before := by
    intro cont
    exact (maskWord_step ge function e l2 before cont slot word (CC.PTree.gss ..)).sound
  have s4 : Runs ge function e (command slot 4) l3 before l4 before := by
    intro cont
    exact (insertZero_step ge function e l3 before cont slot (clearedWord slot word) (CC.PTree.gss ..)).sound
  have s5 : Runs ge function e (command slot 5) l4 before l5 before := by
    intro cont
    exact (writeWordPointer_step ge function e l4 before cont slot binding tagBlock tagOffset
      bindings values binding4 tagRead).sound
  have s6 : Runs ge function e (command slot 6) l5 before l5 middle := by
    intro cont
    have value : l5.get (valueIdent slot) = some (.Vlong (clearedWord slot word)) := by
      simp only [l5,l4,CC.PTree.gso _ _ _ _ (Ne.symm hvw),CC.PTree.gss]
    exact .step _ _ _ _ _ _ (store_step ge function e l5 before middle cont slot tagBlock tagOffset
      (clearedWord slot word) (CC.PTree.gss ..) value tagNonvolatile tagStored) (.refl _) rfl
  have s7 : Runs ge function e (command slot 7) l5 middle l6 middle := by
    intro cont
    exact (readPointer_step ge function e l5 middle cont slot binding pointerBlock pointerOffset
      bindings values binding5 keptPointer).sound
  have s8 : Runs ge function e (command slot 8) l6 middle l6 after := by
    intro cont
    exact .step _ _ _ _ _ _ (clearPointer_step ge function e l6 middle after cont slot pointerBlock
      pointerOffset (CC.PTree.gss ..) pointerNonvolatile pointerStored) (.refl _) rfl
  rw [source]
  exact loop_run (sequence_run
    (loop_run (sequence_run (sequence_run (sequence_run s0 s1) s2)
      (sequence_run s3 (sequence_run s4 (sequence_run s5 s6)))))
    (sequence_run s7 s8)) k

end KProgFormal.ClightRefinement.X86CallFrameClearWord
