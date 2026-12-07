import KProgFormal.ClightRefinement.X86CallFrameStages

noncomputable section
namespace KProgFormal.ClightRefinement.X86CallFrameClearWord

private def primitives : CC.Stmt → List CC.Stmt
  | .Ssequence first rest => primitives first ++ primitives rest
  | .Sloop body _ => primitives body
  | .Sbreak => []
  | other => [other]
def commands (slot : Fin 6) : List CC.Stmt := primitives (X86CallFrameStages.clear slot)
theorem two (slot : Fin 6) : (commands slot).length = 2 := by
  have alternatives : ∀ i : Fin 6, i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 := by decide +kernel
  rcases alternatives slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl
private def command (slot : Fin 6) (i : Fin 2) : CC.Stmt :=
  (commands slot)[i.val]'(by rw [two]; exact i.isLt)
private theorem cases6 : ∀ i : Fin 6, i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 := by decide +kernel
private def setIdent : CC.Stmt → Option CC.Ident
  | .Sset id _ => some id
  | .Sbuiltin (some id) _ _ _ => some id
  | _ => none
private def ident (slot : Fin 6) (index : Fin 2)
    (present : (setIdent (command slot index)).isSome) : CC.Ident :=
  (setIdent (command slot index)).get present

def pointerIdent (slot : Fin 6) : CC.Ident := ident slot 0 (by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl)
def readPointer (slot : Fin 6) : CC.Stmt := command slot 0
def clearPointer (slot : Fin 6) : CC.Stmt := command slot 1

/-- Numeric nibble clearing shared by the producer metadata proofs. -/
def clearedWord (slot : Fin 6) (word : BitVec 64) : BitVec 64 :=
  word &&& ~~~((15#64) <<< (4 * slot.val))
private def pointerTy : CC.Ty := CC.tptr (CC.tvolatile (CC.tptr CC.tvoid))
private def pointerAddress (slot : Fin 6) : CC.Expr :=
  .Eaddrof (.Ederef (.Etempvar (pointerIdent slot) pointerTy)
    (CC.tvolatile (CC.tptr CC.tvoid))) pointerTy

/-- Each exported pointer arm is the pointer read followed by the null store. -/
theorem source (slot : Fin 6) : X86CallFrameStages.clear slot =
    .Ssequence (readPointer slot) (clearPointer slot) := by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

theorem clearPointer_source (slot : Fin 6) : clearPointer slot =
    .Sbuiltin none (.EF_vstore .Mint64) [pointerTy,CC.tvolatile (CC.tptr CC.tvoid)]
      [pointerAddress slot,.Econst_int 0 CC.tint] := by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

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


private def bindingsTy : CC.Ty := .Tstruct X86_program_profile_bpf._x86_sim_inline_bindings CC.noattr
private def valueTy : CC.Ty := .Tstruct X86_program_profile_bpf._x86_sim_inline_value CC.noattr
private def bindingExpr : CC.Expr :=
  .Ederef (.Etempvar X86_program_profile_bpf.___x86_bind (CC.tptr bindingsTy)) bindingsTy
private def pointerExpr (slot : Fin 6) : CC.Expr :=
  .Efield (.Ederef (.Ebinop .Oadd
    (.Efield bindingExpr X86_program_profile_bpf._values (CC.tarray valueTy 6))
    (.Econst_int (CC.Integers.Int.repr slot.val) CC.tint) (CC.tptr valueTy)) valueTy)
    X86_program_profile_bpf._pointer pointerTy

private theorem pointer_source (slot : Fin 6) :
    readPointer slot = .Sset (pointerIdent slot) (pointerExpr slot) := by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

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
  rw [pointer_source slot]
  apply internalRun_of_steps
  all_goals simp only [steps,InternalPath,InternalState,CC.doStep,pointerExpr,bindingExpr,
    CC.doEvalExpr,CC.doDerefLoc,CC.typeof,bindingRead,
    valuesField,pointerField,bindingsTy,valueTy,pointerTy,CC.accessMode,CC.Mem.loadv,read,size,
    CC.Cop.semBinaryOperation,CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semAddPtrInt,CC.Cop.ptrofsOfInt,
    CC.typeconv,CC.removeAttributes,CC.tattr,CC.tptr,CC.tarray,CC.tint,CC.sizeof,values,
    CC.E0,CC.Eapp,true_and,List.nil_append]
  all_goals rfl

/-- The arm writes only its exported pointer temporary. -/
def temps (le : CC.TempEnv) (slot : Fin 6) (block : CC.Block)
    (offset : CC.Integers.Ptrofs) : CC.TempEnv :=
  le.set (pointerIdent slot) (.Vptr block offset)

private theorem safe_names : ∀ slot : Fin 6,
    X86_program_profile_bpf.___x86_bind ≠ pointerIdent slot ∧
    X86_program_profile_bpf.___x86_sv_sp ≠ pointerIdent slot := by decide +kernel

/-- Binding and raw-SP inputs survive the two-command pointer arm. -/
theorem stable_temps (le : CC.TempEnv) (slot : Fin 6) (block : CC.Block)
    (offset : CC.Integers.Ptrofs) :
    (temps le slot block offset).get X86_program_profile_bpf.___x86_bind =
      le.get X86_program_profile_bpf.___x86_bind ∧
    (temps le slot block offset).get X86_program_profile_bpf.___x86_sv_sp =
      le.get X86_program_profile_bpf.___x86_sv_sp := by
  rcases safe_names slot with ⟨binding, sp⟩
  simp only [temps,CC.PTree.gso _ _ _ _ (Ne.symm binding),
    CC.PTree.gso _ _ _ _ (Ne.symm sp),and_self]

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

/-- The two exported commands read the pointer and clear it once. -/
theorem execute_stores (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (before after : CC.Mem) (k : CC.Cont) (slot : Fin 6)
    (binding pointerBlock : CC.Block) (pointerOffset : CC.Integers.Ptrofs)
    (bindings : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_bindings = some X86ShiftLeftCarry.bindingsRecord)
    (values : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (pointerRead : CC.Mem.load CC.Mptr before binding (CC.Integers.Ptrofs.unsigned (X86CallFrameClearWord.pointerOffset slot)) =
      some (.Vptr pointerBlock pointerOffset))
    (pointerNonvolatile : ge.genv_genv.toSenv.block_is_volatile pointerBlock = false)
    (pointerStored : CC.Mem.store .Mint64 before pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset)
      (.Vlong (0#64)) = some after) :
    CC.Star (CC.Step2 ge) (.State function (X86CallFrameStages.clear slot) k e le before) CC.E0
      (.State function .Sskip k e (temps le slot pointerBlock pointerOffset) after) := by
  have first : Runs ge function e (readPointer slot) le before (temps le slot pointerBlock pointerOffset) before := by
    intro cont
    exact (readPointer_step ge function e le before cont slot binding pointerBlock pointerOffset
      bindings values bindingRead pointerRead).sound
  have second : Runs ge function e (clearPointer slot) (temps le slot pointerBlock pointerOffset) before
      (temps le slot pointerBlock pointerOffset) after := by
    intro cont
    exact .step _ _ _ _ _ _ (clearPointer_step ge function e _ before after cont slot pointerBlock
      pointerOffset (CC.PTree.gss ..) pointerNonvolatile pointerStored) (.refl _) rfl
  rw [source]
  exact sequence_run first second k

end KProgFormal.ClightRefinement.X86CallFrameClearWord
