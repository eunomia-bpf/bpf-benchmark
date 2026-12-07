import KProgFormal.ClightRefinement.X86CallFrameEntry

namespace KProgFormal.ClightRefinement.X86CallFramePrefixes

private def cachePart (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source (some (← Lean.Elab.Tactic.getMainTarget))
  Lean.Elab.Term.synthesizeSyntheticMVarsNoPostponing
  Lean.Elab.Tactic.closeMainGoal `exported_frame_prefix
    (← Lean.Meta.withTransparency .all (Lean.Meta.whnf (← Lean.instantiateMVars term)))

noncomputable def cellsPrefix : CC.Stmt := by
  run_tac cachePart (← `(match X86CallFrameEntry.afterSp with | .Ssequence first _ => first | _ => .Sskip))
private noncomputable def rest : CC.Stmt := by
  run_tac cachePart (← `(match X86CallFrameEntry.afterSp with | .Ssequence _ rest => rest | _ => .Sskip))
noncomputable def wordPrefix : CC.Stmt := by
  run_tac cachePart (← `(match rest with | .Ssequence first _ => first | _ => .Sskip))
noncomputable def slots : CC.Stmt := by
  run_tac cachePart (← `(match rest with | .Ssequence _ rest => rest | _ => .Sskip))

private noncomputable def wordLoop : CC.Stmt := by
  run_tac cachePart (← `(match wordPrefix with | .Ssequence _ loop => loop | _ => .Sskip))
private noncomputable def wordBody : CC.Stmt := by
  run_tac cachePart (← `(match wordLoop with | .Sloop body _ => body | _ => .Sskip))
private noncomputable def wordIncrement : CC.Stmt := by
  run_tac cachePart (← `(match wordLoop with | .Sloop _ inc => inc | _ => .Sskip))
private noncomputable def wordWrite : CC.Stmt := by
  run_tac cachePart (← `(match wordBody with
    | .Ssequence _ (.Sifthenelse _ _ (.Sifthenelse _ write _)) => write | _ => .Sskip))

/-- The export computes the live-cell count, clears its packed tag word, then clears pointers. -/
theorem source : X86CallFrameEntry.afterSp =
    .Ssequence cellsPrefix (.Ssequence wordPrefix slots) := rfl

def cells (sp : BitVec 64) : BitVec 64 :=
  if CC.Integers.Int64.cmp .Cle sp (18446744073709551568#64) then 0
  else if CC.Integers.Int64.cmp .Cge sp (0#64) then 6
  else CC.Integers.Int64.divu (sp + 48 + 7) 8

/-- The exported saturation and ceiling division always produce zero through six cells. -/
theorem cells_bounded (sp : BitVec 64) : (cells sp).ult (7#64) = true := by
  simp only [cells, CC.Integers.Int64.cmp, CC.Integers.MI.cmp,
    CC.Integers.MI.lt, CC.Integers.Int64.divu, CC.Integers.MI.divu]
  by_cases low : (!(18446744073709551568#64).slt sp) = true <;>
    by_cases high : (!sp.slt (0#64)) = true
  all_goals simp [low, high]
  all_goals try decide +kernel
  all_goals simp [BitVec.slt, BitVec.toInt] at low high
  all_goals simp [BitVec.ult, BitVec.toNat_udiv, BitVec.toNat_add]
  all_goals omega

private theorem set_twice {α : Type} (i : CC.Ident) (a b : α) (t : CC.PTree α) :
    (t.set i a).set i b = t.set i b := by
  induction i generalizing t with
  | xH => cases t <;> rfl
  | xO i ih => cases t <;> simp only [CC.PTree.set, ih]
  | xI i ih => cases t <;> simp only [CC.PTree.set, ih]

noncomputable def temps (le : CC.TempEnv) (sp : BitVec 64) : CC.TempEnv :=
  (le.set X86_program_profile_bpf._t'1 (.Vlong (cells sp))).set
    X86_program_profile_bpf.___x86_sv_cells (.Vlong (cells sp))

def count (sp : BitVec 64) : Nat :=
  if CC.Integers.Int64.cmp .Cle sp (18446744073709551568#64) then 5 else 9

/-- Cell-count preparation writes only t1 and sv_cells; the memory is identical. -/
theorem cells_run (ge : CC.CGenv) (function : CC.Function) (e : CC.Env)
    (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem) (sp : BitVec 64)
    (observedSp : le.get X86_program_profile_bpf.___x86_sv_sp = some (.Vlong sp)) :
    InternalRun ge (count sp) (.State function cellsPrefix k e le memory)
      (.State function .Sskip k e (temps le sp) memory) := by
  by_cases low : CC.Integers.Int64.cmp .Cle sp (18446744073709551568#64) = true <;>
    by_cases high : CC.Integers.Int64.cmp .Cge sp (0#64) = true
  all_goals simp only [count, temps, cells, low, high, ↓reduceIte]
  all_goals apply internalRun_of_steps
  all_goals simp +decide [steps, InternalPath, InternalState, cellsPrefix, CC.doStep,
    CC.doEvalExpr, CC.typeof, observedSp, CC.PTree.gss, CC.PTree.gso, set_twice,
    CC.Cop.semBinaryOperation, CC.Cop.semCmp, CC.Cop.classifyCmp,
    CC.Cop.semUnaryOperation, CC.Cop.semNeg, CC.Cop.classifyNeg,
    CC.Cop.semAdd, CC.Cop.classifyAdd, CC.Cop.semBinarith, CC.Cop.classifyBinarith, CC.Cop.binarithType,
    CC.Cop.semDiv,
    CC.Cop.semCast, CC.Cop.classifyCast, CC.Cop.castIntInt, CC.Cop.castIntLong,
    CC.Cop.boolVal, CC.Cop.classifyBool, CC.Val.ofBool, CC.Val.Vtrue, CC.Val.Vfalse,
    CC.typeconv, CC.removeAttributes, CC.tattr, CC.tint, CC.tuint, CC.tlong, CC.tulong,
    CC.Integers.Int.repr, CC.Integers.Int64.repr, CC.Integers.MI.repr,
    CC.Integers.Int.unsigned, CC.Integers.MI.unsigned,
    CC.Integers.Int.signed, CC.Integers.MI.signed,
    CC.Integers.Int.eq, CC.Integers.MI.eq, CC.Integers.Int.zero, CC.Integers.Int.one, CC.Integers.MI.zero, CC.Integers.MI.one,
    CC.Integers.Int64.neg, CC.Integers.MI.neg,
    CC.Integers.Int64.eq, CC.Integers.Int64.zero, CC.Integers.Int64.divu, CC.Integers.MI.divu,
    CC.Integers.Int64.add, CC.Integers.MI.add, low, high, CC.E0, CC.Eapp]

/-- Both inputs used by the six guards survive the first prefix. -/
theorem stable_temps (le : CC.TempEnv) (sp : BitVec 64) :
    (temps le sp).get X86_program_profile_bpf.___x86_bind = le.get X86_program_profile_bpf.___x86_bind ∧
    (temps le sp).get X86_program_profile_bpf.___x86_sv_sp = le.get X86_program_profile_bpf.___x86_sv_sp := by
  simp +decide [temps, CC.PTree.gso]

/-- With no live cells, the packed-word prefix increments its counter to one
and preserves every byte of memory and every other temporary. -/
theorem word_run_zero (ge : CC.CGenv) (function : CC.Function) (e : CC.Env)
    (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (observedCells : le.get X86_program_profile_bpf.___x86_sv_cells = some (.Vlong 0)) :
    InternalRun ge 17 (.State function wordPrefix k e le memory)
      (.State function .Sskip k e
        (le.set X86_program_profile_bpf.___x86_sv_word (.Vint 1)) memory) := by
  apply internalRun_of_steps
  all_goals simp +decide [steps, InternalPath, InternalState, wordPrefix, CC.doStep,
    CC.doEvalExpr, CC.typeof, observedCells, CC.PTree.gss, CC.PTree.gso, set_twice,
    CC.Cop.semBinaryOperation, CC.Cop.semCmp, CC.Cop.classifyCmp,
    CC.Cop.semAdd, CC.Cop.classifyAdd, CC.Cop.semMul,
    CC.Cop.semBinarith, CC.Cop.classifyBinarith, CC.Cop.binarithType, CC.Cop.semDiv,
    CC.Cop.semCast, CC.Cop.classifyCast, CC.Cop.castIntInt, CC.Cop.castIntLong,
    CC.Cop.boolVal, CC.Cop.classifyBool, CC.Val.ofBool, CC.Val.Vtrue, CC.Val.Vfalse,
    CC.typeconv, CC.removeAttributes, CC.tattr, CC.tint, CC.tuint, CC.tlong, CC.tulong,
    CC.Integers.Int.repr, CC.Integers.Int64.repr, CC.Integers.MI.repr,
    CC.Integers.Int.unsigned, CC.Integers.MI.unsigned,
    CC.Integers.Int.signed, CC.Integers.MI.signed,
    CC.Integers.Int.eq, CC.Integers.MI.eq, CC.Integers.Int.zero, CC.Integers.Int.one,
    CC.Integers.MI.zero, CC.Integers.MI.one,
    CC.Integers.Int64.add, CC.Integers.Int.add, CC.Integers.MI.add,
    CC.Integers.Int64.mul, CC.Integers.MI.mul,
    CC.Integers.Int64.divu, CC.Integers.MI.divu,
    CC.Integers.Int64.cmpu, CC.Integers.Int.cmpu, CC.Integers.MI.cmpu,
    CC.Integers.Int64.eq, CC.E0, CC.Eapp]

private noncomputable def bindingMembers : List CC.Member := by
  run_tac cachePart (← `(X86ShiftLeftCarry.bindingsRecord.co_members))

private theorem tagword_offset (ce : CC.CompositeEnv)
    (layout : ce.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord) :
    CC.fieldOffset ce X86_program_profile_bpf._tagw X86ShiftLeftCarry.bindingsRecord.co_members = .OK (64,.Full) := by
  have aligned : X86ShiftLeftCarry.valueRecord.co_alignof = 8 := rfl
  change CC.fieldOffset ce X86_program_profile_bpf._tagw bindingMembers = _
  simp +decide [bindingMembers, CC.fieldOffset, CC.fieldOffsetRec, CC.layoutField,
    CC.nextField, CC.bitalignof, CC.bitsizeof, CC.alignof, CC.sizeof, CC.alignAttr,
    CC.Ty.attr, CC.align, CC.zdiv, CC.tptr, CC.tarray, CC.noattr, layout, aligned]

def clearedWord (n : Fin 7) (word : BitVec 64) : BitVec 64 :=
  CC.Integers.Int64.and word (CC.Integers.Int64.shl
    (CC.Integers.Int64.not 0) (CC.Integers.Int64.repr (4 * n.val)))

noncomputable def wordTemps (le : CC.TempEnv) (block : CC.Block)
    (offset : BitVec 64) (word : BitVec 64) : CC.TempEnv :=
  ((((le.set X86_program_profile_bpf.___x86_sv_word (.Vint 0)).set
    X86_program_profile_bpf._t'8 (.Vptr block offset)).set
    X86_program_profile_bpf._t'9 (.Vptr block offset)).set
    X86_program_profile_bpf._t'10 (.Vlong word)).set
    X86_program_profile_bpf.___x86_sv_word (.Vint 1)

set_option maxHeartbeats 1500000 in
/-- A positive live-cell count up to six clears the low tag nibbles in one
packed-word store. The counter finishes at one; other blocks keep their loads. -/
theorem word_run_positive (ge : CC.CGenv) (function : CC.Function) (e : CC.Env)
    (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (binding block : CC.Block) (offset : BitVec 64) (word : BitVec 64) (n : Fin 7)
    (positive : n.val ≠ 0)
    (bindings : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_bindings = some X86ShiftLeftCarry.bindingsRecord)
    (values : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding (0#64)))
    (observedCells : le.get X86_program_profile_bpf.___x86_sv_cells = some (.Vlong (CC.Integers.Int64.repr n.val)))
    (header : CC.Mem.load CC.Mptr memory binding 64 = some (.Vptr block offset))
    (wordRead : CC.Mem.load .Mint64 memory block (CC.Integers.Ptrofs.unsigned offset) = some (.Vlong word))
    (writable : CC.Mem.validAccess memory .Mint64 block (CC.Integers.Ptrofs.unsigned offset) .Writable = true) :
    ∃ after, CC.Mem.store .Mint64 memory block (CC.Integers.Ptrofs.unsigned offset)
      (.Vlong (clearedWord n word)) = some after ∧
    InternalRun ge 27 (.State function wordPrefix k e le memory)
      (.State function .Sskip k e (wordTemps le block offset word) after) ∧
    after.access = memory.access ∧ after.nextblock = memory.nextblock ∧
    (∀ chunk other loc, other ≠ block →
      CC.Mem.load chunk after other loc = CC.Mem.load chunk memory other loc) := by
  have address : CC.lvalOfField ge
      (.Tstruct X86_program_profile_bpf._x86_sim_inline_bindings CC.noattr)
      X86_program_profile_bpf._tagw (.Vptr binding (0#64)) = some (binding,(64#64),.Full) := by
    simp only [CC.lvalOfField, bindings, tagword_offset _ values]
    rfl
  have atZero : offset + (0#64) = offset := BitVec.add_zero _
  have readWord : CC.Mem.load .Mint64 memory block (Int.ofNat offset.toNat) = some (.Vlong word) := wordRead
  have existsStore : ∃ after, CC.Mem.store .Mint64 memory block
      (CC.Integers.Ptrofs.unsigned offset) (.Vlong (clearedWord n word)) = some after := by
    simp only [CC.Mem.store, writable, ite_true]
    exact ⟨_, rfl⟩
  obtain ⟨after, stored⟩ := existsStore
  refine ⟨after, stored, ?_, CC.Mem.store_access stored, CC.Mem.store_nextblock stored, ?_⟩
  · have cases7 : ∀ i : Fin 7, i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 ∨ i = 6 := by decide +kernel
    rcases cases7 n with rfl | rfl | rfl | rfl | rfl | rfl | rfl
    · exact (positive rfl).elim
    all_goals
      let initial := le.set X86_program_profile_bpf.___x86_sv_word (.Vint 0)
      let middle := ((initial.set X86_program_profile_bpf._t'8 (.Vptr block offset)).set
        X86_program_profile_bpf._t'9 (.Vptr block offset)).set X86_program_profile_bpf._t'10 (.Vlong word)
      let loopCont := CC.Cont.Kloop1 wordBody wordIncrement k
      have entered : InternalRun ge 9 (.State function wordPrefix k e le memory)
          (.State function wordWrite loopCont e initial memory) := by
        apply internalRun_of_steps
        all_goals simp +decide [steps, InternalPath, InternalState, wordPrefix, wordBody, wordIncrement, wordWrite, initial, loopCont, middle, CC.doStep,
      CC.doEvalExpr, CC.typeof, observedCells, address, bindingRead, header, wordRead, readWord, atZero, BitVec.add_zero, stored,
        wordTemps, clearedWord, CC.doEvalLvalue, CC.doDerefLoc, CC.doAssignLoc,
        CC.accessMode, CC.Mem.loadv, CC.Mem.storev, CC.sizeof, CC.tptr,
        CC.Cop.semAddPtrInt, CC.Cop.ptrofsOfInt, CC.Integers.Ptrofs.of_ints,
      CC.Integers.Int64.sub, CC.Integers.MI.sub, CC.Integers.MI.iwordsize,
      CC.Cop.semSub, CC.Cop.classifySub, CC.Cop.classifyNotint,
      CC.Cop.semAnd, CC.Cop.semShl, CC.Cop.semShift, CC.Cop.classifyShift,
        CC.Cop.semUnaryOperation, CC.Cop.semNotint,
        CC.Integers.Ptrofs.repr, CC.Integers.Ptrofs.of_int,
      CC.Integers.Ptrofs.unsigned, CC.Integers.Ptrofs.add, CC.Integers.Ptrofs.mul, CC.Integers.Ptrofs.of_intu,
        CC.Integers.Int64.and, CC.Integers.MI.and, CC.Integers.Int64.not, CC.Integers.MI.not,
        CC.Integers.Int64.shl, CC.Integers.MI.shl, CC.Integers.Int64.ltu, CC.Integers.MI.ltu, CC.Integers.Int64.iwordsize, CC.PTree.gss, CC.PTree.gso, set_twice,
      CC.Cop.semBinaryOperation, CC.Cop.semCmp, CC.Cop.classifyCmp,
      CC.Cop.semAdd, CC.Cop.classifyAdd, CC.Cop.semMul,
      CC.Cop.semBinarith, CC.Cop.classifyBinarith, CC.Cop.binarithType, CC.Cop.semDiv,
      CC.Cop.semCast, CC.Cop.classifyCast, CC.Cop.castIntInt, CC.Cop.castIntLong,
      CC.Cop.boolVal, CC.Cop.classifyBool, CC.Val.ofBool, CC.Val.Vtrue, CC.Val.Vfalse,
      CC.typeconv, CC.removeAttributes, CC.tattr, CC.tint, CC.tuint, CC.tlong, CC.tulong,
      CC.Integers.Int.repr, CC.Integers.Int64.repr, CC.Integers.MI.repr,
      CC.Integers.Int.unsigned, CC.Integers.MI.unsigned,
      CC.Integers.Int.signed, CC.Integers.MI.signed,
      CC.Integers.Int.eq, CC.Integers.MI.eq, CC.Integers.Int.zero, CC.Integers.Int.one,
      CC.Integers.MI.zero, CC.Integers.MI.one,
      CC.Integers.Int64.add, CC.Integers.Int.add, CC.Integers.MI.add,
      CC.Integers.Int64.mul, CC.Integers.MI.mul,
      CC.Integers.Int64.divu, CC.Integers.MI.divu,
      CC.Integers.Int64.cmpu, CC.Integers.Int.cmpu, CC.Integers.MI.cmpu,
      CC.Integers.Int64.eq, CC.E0, CC.Eapp]
      have written : InternalRun ge 10 (.State function wordWrite loopCont e initial memory)
          (.State function .Sskip loopCont e middle after) := by
        apply internalRun_of_steps
        all_goals simp +decide [steps, InternalPath, InternalState, wordPrefix, wordBody, wordIncrement, wordWrite, initial, loopCont, middle, CC.doStep,
      CC.doEvalExpr, CC.typeof, observedCells, address, bindingRead, header, wordRead, readWord, atZero, BitVec.add_zero, stored,
        wordTemps, clearedWord, CC.doEvalLvalue, CC.doDerefLoc, CC.doAssignLoc,
        CC.accessMode, CC.Mem.loadv, CC.Mem.storev, CC.sizeof, CC.tptr,
        CC.Cop.semAddPtrInt, CC.Cop.ptrofsOfInt, CC.Integers.Ptrofs.of_ints,
      CC.Integers.Int64.sub, CC.Integers.MI.sub, CC.Integers.MI.iwordsize,
      CC.Cop.semSub, CC.Cop.classifySub, CC.Cop.classifyNotint,
      CC.Cop.semAnd, CC.Cop.semShl, CC.Cop.semShift, CC.Cop.classifyShift,
        CC.Cop.semUnaryOperation, CC.Cop.semNotint,
        CC.Integers.Ptrofs.repr, CC.Integers.Ptrofs.of_int,
      CC.Integers.Ptrofs.unsigned, CC.Integers.Ptrofs.add, CC.Integers.Ptrofs.mul, CC.Integers.Ptrofs.of_intu,
        CC.Integers.Int64.and, CC.Integers.MI.and, CC.Integers.Int64.not, CC.Integers.MI.not,
        CC.Integers.Int64.shl, CC.Integers.MI.shl, CC.Integers.Int64.ltu, CC.Integers.MI.ltu, CC.Integers.Int64.iwordsize, CC.PTree.gss, CC.PTree.gso, set_twice,
      CC.Cop.semBinaryOperation, CC.Cop.semCmp, CC.Cop.classifyCmp,
      CC.Cop.semAdd, CC.Cop.classifyAdd, CC.Cop.semMul,
      CC.Cop.semBinarith, CC.Cop.classifyBinarith, CC.Cop.binarithType, CC.Cop.semDiv,
      CC.Cop.semCast, CC.Cop.classifyCast, CC.Cop.castIntInt, CC.Cop.castIntLong,
      CC.Cop.boolVal, CC.Cop.classifyBool, CC.Val.ofBool, CC.Val.Vtrue, CC.Val.Vfalse,
      CC.typeconv, CC.removeAttributes, CC.tattr, CC.tint, CC.tuint, CC.tlong, CC.tulong,
      CC.Integers.Int.repr, CC.Integers.Int64.repr, CC.Integers.MI.repr,
      CC.Integers.Int.unsigned, CC.Integers.MI.unsigned,
      CC.Integers.Int.signed, CC.Integers.MI.signed,
      CC.Integers.Int.eq, CC.Integers.MI.eq, CC.Integers.Int.zero, CC.Integers.Int.one,
      CC.Integers.MI.zero, CC.Integers.MI.one,
      CC.Integers.Int64.add, CC.Integers.Int.add, CC.Integers.MI.add,
      CC.Integers.Int64.mul, CC.Integers.MI.mul,
      CC.Integers.Int64.divu, CC.Integers.MI.divu,
      CC.Integers.Int64.cmpu, CC.Integers.Int.cmpu, CC.Integers.MI.cmpu,
      CC.Integers.Int64.eq, CC.E0, CC.Eapp]
        all_goals rw (transparency := .all) [atZero, readWord]
        all_goals simp +decide [steps, InternalPath, InternalState, wordPrefix, wordBody, wordIncrement, wordWrite, initial, loopCont, middle, CC.doStep,
      CC.doEvalExpr, CC.typeof, observedCells, address, bindingRead, header, wordRead, readWord, atZero, BitVec.add_zero, stored,
        wordTemps, clearedWord, CC.doEvalLvalue, CC.doDerefLoc, CC.doAssignLoc,
        CC.accessMode, CC.Mem.loadv, CC.Mem.storev, CC.sizeof, CC.tptr,
        CC.Cop.semAddPtrInt, CC.Cop.ptrofsOfInt, CC.Integers.Ptrofs.of_ints,
      CC.Integers.Int64.sub, CC.Integers.MI.sub, CC.Integers.MI.iwordsize,
      CC.Cop.semSub, CC.Cop.classifySub, CC.Cop.classifyNotint,
      CC.Cop.semAnd, CC.Cop.semShl, CC.Cop.semShift, CC.Cop.classifyShift,
        CC.Cop.semUnaryOperation, CC.Cop.semNotint,
        CC.Integers.Ptrofs.repr, CC.Integers.Ptrofs.of_int,
      CC.Integers.Ptrofs.unsigned, CC.Integers.Ptrofs.add, CC.Integers.Ptrofs.mul, CC.Integers.Ptrofs.of_intu,
        CC.Integers.Int64.and, CC.Integers.MI.and, CC.Integers.Int64.not, CC.Integers.MI.not,
        CC.Integers.Int64.shl, CC.Integers.MI.shl, CC.Integers.Int64.ltu, CC.Integers.MI.ltu, CC.Integers.Int64.iwordsize, CC.PTree.gss, CC.PTree.gso, set_twice,
      CC.Cop.semBinaryOperation, CC.Cop.semCmp, CC.Cop.classifyCmp,
      CC.Cop.semAdd, CC.Cop.classifyAdd, CC.Cop.semMul,
      CC.Cop.semBinarith, CC.Cop.classifyBinarith, CC.Cop.binarithType, CC.Cop.semDiv,
      CC.Cop.semCast, CC.Cop.classifyCast, CC.Cop.castIntInt, CC.Cop.castIntLong,
      CC.Cop.boolVal, CC.Cop.classifyBool, CC.Val.ofBool, CC.Val.Vtrue, CC.Val.Vfalse,
      CC.typeconv, CC.removeAttributes, CC.tattr, CC.tint, CC.tuint, CC.tlong, CC.tulong,
      CC.Integers.Int.repr, CC.Integers.Int64.repr, CC.Integers.MI.repr,
      CC.Integers.Int.unsigned, CC.Integers.MI.unsigned,
      CC.Integers.Int.signed, CC.Integers.MI.signed,
      CC.Integers.Int.eq, CC.Integers.MI.eq, CC.Integers.Int.zero, CC.Integers.Int.one,
      CC.Integers.MI.zero, CC.Integers.MI.one,
      CC.Integers.Int64.add, CC.Integers.Int.add, CC.Integers.MI.add,
      CC.Integers.Int64.mul, CC.Integers.MI.mul,
      CC.Integers.Int64.divu, CC.Integers.MI.divu,
      CC.Integers.Int64.cmpu, CC.Integers.Int.cmpu, CC.Integers.MI.cmpu,
      CC.Integers.Int64.eq, CC.E0, CC.Eapp]
        all_goals rw (transparency := .all) [atZero, stored]
        all_goals simp +decide [steps, InternalPath, InternalState, CC.doStep, middle, initial, loopCont, CC.E0, CC.Eapp]
      have finished : InternalRun ge 8 (.State function .Sskip loopCont e middle after)
          (.State function .Sskip k e (wordTemps le block offset word) after) := by
        apply internalRun_of_steps
        all_goals simp +decide [steps, InternalPath, InternalState, wordPrefix, wordBody, wordIncrement, wordWrite, initial, loopCont, middle, CC.doStep,
      CC.doEvalExpr, CC.typeof, observedCells, address, bindingRead, header, wordRead, readWord, atZero, BitVec.add_zero, stored,
        wordTemps, clearedWord, CC.doEvalLvalue, CC.doDerefLoc, CC.doAssignLoc,
        CC.accessMode, CC.Mem.loadv, CC.Mem.storev, CC.sizeof, CC.tptr,
        CC.Cop.semAddPtrInt, CC.Cop.ptrofsOfInt, CC.Integers.Ptrofs.of_ints,
      CC.Integers.Int64.sub, CC.Integers.MI.sub, CC.Integers.MI.iwordsize,
      CC.Cop.semSub, CC.Cop.classifySub, CC.Cop.classifyNotint,
      CC.Cop.semAnd, CC.Cop.semShl, CC.Cop.semShift, CC.Cop.classifyShift,
        CC.Cop.semUnaryOperation, CC.Cop.semNotint,
        CC.Integers.Ptrofs.repr, CC.Integers.Ptrofs.of_int,
      CC.Integers.Ptrofs.unsigned, CC.Integers.Ptrofs.add, CC.Integers.Ptrofs.mul, CC.Integers.Ptrofs.of_intu,
        CC.Integers.Int64.and, CC.Integers.MI.and, CC.Integers.Int64.not, CC.Integers.MI.not,
        CC.Integers.Int64.shl, CC.Integers.MI.shl, CC.Integers.Int64.ltu, CC.Integers.MI.ltu, CC.Integers.Int64.iwordsize, CC.PTree.gss, CC.PTree.gso, set_twice,
      CC.Cop.semBinaryOperation, CC.Cop.semCmp, CC.Cop.classifyCmp,
      CC.Cop.semAdd, CC.Cop.classifyAdd, CC.Cop.semMul,
      CC.Cop.semBinarith, CC.Cop.classifyBinarith, CC.Cop.binarithType, CC.Cop.semDiv,
      CC.Cop.semCast, CC.Cop.classifyCast, CC.Cop.castIntInt, CC.Cop.castIntLong,
      CC.Cop.boolVal, CC.Cop.classifyBool, CC.Val.ofBool, CC.Val.Vtrue, CC.Val.Vfalse,
      CC.typeconv, CC.removeAttributes, CC.tattr, CC.tint, CC.tuint, CC.tlong, CC.tulong,
      CC.Integers.Int.repr, CC.Integers.Int64.repr, CC.Integers.MI.repr,
      CC.Integers.Int.unsigned, CC.Integers.MI.unsigned,
      CC.Integers.Int.signed, CC.Integers.MI.signed,
      CC.Integers.Int.eq, CC.Integers.MI.eq, CC.Integers.Int.zero, CC.Integers.Int.one,
      CC.Integers.MI.zero, CC.Integers.MI.one,
      CC.Integers.Int64.add, CC.Integers.Int.add, CC.Integers.MI.add,
      CC.Integers.Int64.mul, CC.Integers.MI.mul,
      CC.Integers.Int64.divu, CC.Integers.MI.divu,
      CC.Integers.Int64.cmpu, CC.Integers.Int.cmpu, CC.Integers.MI.cmpu,
      CC.Integers.Int64.eq, CC.E0, CC.Eapp]
      exact entered.trans (written.trans finished)
  · intro chunk other loc different
    exact CC.Mem.load_store_other stored chunk other loc (.inl different)

/-- The packed-word prefix preserves the binding, raw SP and cell-count inputs. -/
theorem stable_word_temps (le : CC.TempEnv) (block : CC.Block)
    (offset : BitVec 64) (word : BitVec 64) :
    (wordTemps le block offset word).get X86_program_profile_bpf.___x86_bind = le.get X86_program_profile_bpf.___x86_bind ∧
    (wordTemps le block offset word).get X86_program_profile_bpf.___x86_sv_sp = le.get X86_program_profile_bpf.___x86_sv_sp ∧
    (wordTemps le block offset word).get X86_program_profile_bpf.___x86_sv_cells = le.get X86_program_profile_bpf.___x86_sv_cells := by
  simp +decide [wordTemps, CC.PTree.gso]

/-- Every reachable live-cell count has a complete packed-word execution,
including the zero-cell path that retains the entire memory. -/
theorem word_run (ge : CC.CGenv) (function : CC.Function) (e : CC.Env)
    (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (binding block : CC.Block) (offset : BitVec 64) (word : BitVec 64) (n : Fin 7)
    (bindings : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_bindings = some X86ShiftLeftCarry.bindingsRecord)
    (values : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding (0#64)))
    (observedCells : le.get X86_program_profile_bpf.___x86_sv_cells = some (.Vlong (CC.Integers.Int64.repr n.val)))
    (header : CC.Mem.load CC.Mptr memory binding 64 = some (.Vptr block offset))
    (wordRead : CC.Mem.load .Mint64 memory block (CC.Integers.Ptrofs.unsigned offset) = some (.Vlong word))
    (writable : CC.Mem.validAccess memory .Mint64 block (CC.Integers.Ptrofs.unsigned offset) .Writable = true) :
    ∃ after finalTemps, CC.Star (CC.Step2 ge) (.State function wordPrefix k e le memory) CC.E0
      (.State function .Sskip k e finalTemps after) ∧
    after.access = memory.access ∧ after.nextblock = memory.nextblock ∧
    (∀ chunk other loc, other ≠ block → CC.Mem.load chunk after other loc = CC.Mem.load chunk memory other loc) ∧
    finalTemps.get X86_program_profile_bpf.___x86_bind = le.get X86_program_profile_bpf.___x86_bind ∧
    finalTemps.get X86_program_profile_bpf.___x86_sv_sp = le.get X86_program_profile_bpf.___x86_sv_sp ∧
    (∃ value : BitVec 64, CC.Mem.load .Mint64 after block (CC.Integers.Ptrofs.unsigned offset) = some (.Vlong value)) := by
  by_cases zero : n.val = 0
  · have valueZero : CC.Integers.Int64.repr n.val = 0 := by rw [zero]; rfl
    rw [valueZero] at observedCells
    refine ⟨memory, le.set X86_program_profile_bpf.___x86_sv_word (.Vint 1),
      (word_run_zero ge function e le k memory observedCells).sound, rfl, rfl, ?_, ?_, ?_, word, wordRead⟩
    · intro chunk other loc different; rfl
    all_goals simp +decide [CC.PTree.gso]
  · obtain ⟨after, stored, run, access, frontier, frame⟩ := word_run_positive ge function e le k memory
      binding block offset word n zero bindings values bindingRead observedCells header wordRead writable
    have kept := stable_word_temps le block offset word
    exact ⟨after, _, run.sound, access, frontier, frame, kept.1, kept.2.1, _, CC.Mem.load_store_same stored⟩

end KProgFormal.ClightRefinement.X86CallFramePrefixes
