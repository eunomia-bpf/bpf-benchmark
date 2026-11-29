import KProgFormal.ClightRefinement.Arm64CiliumCallerXDPReaderEntry

set_option Elab.async false
set_option linter.unusedSimpArgs false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerXDPReaderTag

open Arm64CiliumCallerLinkedProgram (ge)
open Arm64MemcpyReadCall (reader)

private structure Parts where
  tagLoop : CC.Stmt
  tagBody : CC.Stmt
  regSet : CC.Stmt
  tagRest : CC.Stmt
  read : CC.Stmt
  rest : CC.Stmt
  normal : CC.Stmt
  inner : CC.Stmt
  root : CC.Stmt
  rootRest : CC.Stmt
  slot : CC.Stmt
  slotRest : CC.Stmt
  byte : CC.Stmt
  widen : CC.Stmt
  copy : CC.Stmt
  tagCopy : CC.Stmt
  afterTag : CC.Stmt

private def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let actual ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless actual.isAppOfArity ctor arity do throwError "original memory-reader source tag path changed"
      pure actual.getAppArgs
    let outer ← peel (← Lean.Elab.Term.elabTerm (← `(Arm64MemcpyReadOffset.tagRest)) none) ``CC.Stmt.Ssequence 2
    let loop ← peel outer[0]! ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let tagRest ← peel body[1]! ``CC.Stmt.Ssequence 2
    let guards ← peel tagRest[0]! ``CC.Stmt.Sifthenelse 3
    let rest ← peel guards[2]! ``CC.Stmt.Sifthenelse 3
    let normal ← peel rest[1]! ``CC.Stmt.Ssequence 2
    let inner ← peel normal[0]! ``CC.Stmt.Ssequence 2
    let rootRest ← peel inner[1]! ``CC.Stmt.Ssequence 2
    let slotRest ← peel rootRest[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_memcpy_tag_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[outer[0]!,loop[0]!,body[0]!,body[1]!,tagRest[0]!,guards[2]!,rest[1]!,
        normal[0]!,inner[0]!,inner[1]!,rootRest[0]!,rootRest[1]!,slotRest[0]!,slotRest[1]!,normal[1]!,tagRest[1]!,outer[1]!])
private def cachePart (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_memcpy_tag_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private def tagLoop : CC.Stmt := by run_tac cachePart (← `(parts.tagLoop))
private def tagBody : CC.Stmt := by run_tac cachePart (← `(parts.tagBody))
private def regSet : CC.Stmt := by run_tac cachePart (← `(parts.regSet))
private def tagRest : CC.Stmt := by run_tac cachePart (← `(parts.tagRest))
private def rest : CC.Stmt := by run_tac cachePart (← `(parts.rest))
private def normal : CC.Stmt := by run_tac cachePart (← `(parts.normal))
private def inner : CC.Stmt := by run_tac cachePart (← `(parts.inner))
private def root : CC.Stmt := by run_tac cachePart (← `(parts.root))
private def rootRest : CC.Stmt := by run_tac cachePart (← `(parts.rootRest))
private def slot : CC.Stmt := by run_tac cachePart (← `(parts.slot))
private def slotRest : CC.Stmt := by run_tac cachePart (← `(parts.slotRest))
private def byte : CC.Stmt := by run_tac cachePart (← `(parts.byte))
private def widen : CC.Stmt := by run_tac cachePart (← `(parts.widen))
private def copy : CC.Stmt := by run_tac cachePart (← `(parts.copy))
private def tagCopy : CC.Stmt := by run_tac cachePart (← `(parts.tagCopy))
private def readStmt : CC.Stmt := by run_tac cachePart (← `(parts.read))
def afterTag : CC.Stmt := by run_tac cachePart (← `(parts.afterTag))
private theorem source : Arm64MemcpyReadOffset.tagRest = .Ssequence tagLoop afterTag := rfl
private theorem normal_source : normal = .Ssequence inner copy := rfl
private theorem inner_source : inner = .Ssequence root rootRest := rfl
private theorem rootRest_source : rootRest = .Ssequence slot slotRest := rfl
private theorem slotRest_source : slotRest = .Ssequence byte widen := rfl
private def cont (k : CC.Cont) : CC.Cont := .Kseq tagCopy (.Kloop1 tagBody .Sbreak (.Kseq afterTag k))
def selectedTemps (le : CC.TempEnv) : CC.TempEnv := le.set Arm64Program.___a64_l_reg__2 (.Vlong 19)
private noncomputable def entryComposite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerLinkedHeaderSource.layout
    let lookup := info.type.getAppArgs[0]!
    let rhs := lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "actual linked entry composite absent"
    Lean.Elab.Tactic.closeMainGoal `actual_linked_entry_composite rhs.getAppArgs[1]!
private theorem layout :
    ge.genv_cenv.get Arm64Program._kprog_arm64_entry = some entryComposite ∧
    CC.fieldOffset ge.genv_cenv Arm64Program._tag_cells entryComposite.co_members = .OK (8,.Full) := by
  refine ⟨Arm64CiliumCallerLinkedHeaderSource.layout.1,?_⟩
  have field : (Arm64CiliumCallerHeaderSource.declaration 1).field = Arm64Program._tag_cells := by decide +kernel
  have actual := Arm64CiliumCallerLinkedHeaderSource.layout.2 1
  rw [field] at actual
  exact actual

private theorem root_step (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (entry table : CC.Block)
    (hentry : le.get Arm64Program._entry = some (.Vptr entry 0))
    (read : CC.Mem.load CC.Mptr m entry 8 = some (.Vptr table 0)) :
    CC.doStep ge (.State reader root k e le m) =
      some (CC.E0,.State reader .Sskip k e (le.set Arm64Program._t'131 (.Vptr table 0)) m) := by
  simp only [root,CC.doStep,CC.doEvalExpr,CC.doEvalLvalue,hentry,CC.lvalOfField,layout.1,layout.2,
    CC.typeof,CC.tptr,CC.tuchar,CC.typeconv,CC.removeAttributes,CC.tattr,
    CC.doDerefLoc,CC.accessMode,CC.Mptr,CC.Archi.ptr64,CC.Integers.Ptrofs.add,CC.Integers.MI.add,
    CC.Integers.Ptrofs.unsigned,CC.Integers.MI.unsigned,CC.Mem.loadv,ite_true]
  have offset : (((((0 : CC.Integers.Ptrofs) + CC.Integers.Ptrofs.repr 8).toNat) : Nat) : Int) = 8 := by decide +kernel
  rw [offset,show CC.Mem.load .Mint64 m entry 8 = some (.Vptr table 0) from read]

private theorem slot_step (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (table cell : CC.Block)
    (hroot : le.get Arm64Program._t'131 = some (.Vptr table 0))
    (hreg : le.get Arm64Program.___a64_l_reg__2 = some (.Vlong 19))
    (read : CC.Mem.load CC.Mptr m table 152 = some (.Vptr cell 0)) :
    CC.doStep ge (.State reader slot k e le m) =
      some (CC.E0,.State reader .Sskip k e (le.set Arm64Program._t'132 (.Vptr cell 0)) m) := by
  simp only [slot,CC.doStep,CC.doEvalExpr,hroot,hreg,CC.doEvalLvalue,
    CC.Cop.semBinaryOperation,CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semAddPtrInt,CC.Cop.ptrofsOfInt,
    CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,CC.typeof,CC.typeconv,CC.removeAttributes,CC.tattr,
    CC.tptr,CC.tuchar,CC.tulong,CC.tint,CC.Archi.ptr64,CC.sizeof,CC.alignof,
    CC.Integers.Int.repr,CC.Integers.Int64.unsigned,CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,
    CC.Integers.MI.repr,CC.Integers.MI.unsigned,CC.Integers.Int.signed,CC.Integers.MI.signed,
    CC.Integers.Ptrofs.add,CC.Integers.Ptrofs.mul,CC.Integers.Ptrofs.repr,CC.Integers.MI.add,CC.Integers.MI.mul,
    CC.doDerefLoc,CC.accessMode,CC.Mptr,CC.Mem.loadv,CC.Integers.Ptrofs.unsigned,ite_true,ite_false]
  change (match CC.Mem.load .Mint64 m table 152 with
    | some value => some (CC.E0,CC.State.State reader .Sskip k e (le.set Arm64Program._t'132 value) m)
    | none => none) = _
  rw [show CC.Mem.load .Mint64 m table 152 = some (.Vptr cell 0) from read]

private theorem byte_step (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (cell : CC.Block) (tag : BitVec 8)
    (hptr : le.get Arm64Program._t'132 = some (.Vptr cell 0))
    (read : CC.Mem.load .Mint8unsigned m cell 0 = some (.Vint (tag.setWidth 32))) :
    CC.doStep ge (.State reader byte k e le m) =
      some (CC.E0,.State reader .Sskip k e (le.set Arm64Program._t'133 (.Vint (tag.setWidth 32))) m) := by
  simp only [byte,CC.doStep,CC.doEvalExpr,CC.doEvalLvalue,hptr,CC.doDerefLoc,CC.accessMode,
    CC.typeof,CC.tuchar,CC.tattr,CC.Mem.loadv,CC.Integers.Ptrofs.unsigned,CC.Integers.MI.unsigned]
  change (match CC.Mem.load .Mint8unsigned m cell 0 with
    | some value => some (CC.E0,CC.State.State reader .Sskip k e (le.set Arm64Program._t'133 value) m)
    | none => none) = _
  rw [read]

def temps (le : CC.TempEnv) (table cell : CC.Block) (tag : BitVec 8) : CC.TempEnv :=
  (((((le.set Arm64Program._t'131 (.Vptr table 0)).set Arm64Program._t'132 (.Vptr cell 0)).set
    Arm64Program._t'133 (.Vint (tag.setWidth 32))).set Arm64Program._t'15 (.Vint (tag.setWidth 32))).set
    Arm64Program._t'15 (.Vint (tag.setWidth 32)))

/-- Execute both original R19 guards, the actual table/slot/byte loads and
both original casts in fifteen transitions, retaining all source state. -/
theorem read (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (entry table cell : CC.Block) (tag : BitVec 8)
    (hentry : le.get Arm64Program._entry = some (.Vptr entry 0))
    (hreg : le.get Arm64Program.___a64_l_reg__2 = some (.Vlong 19))
    (header : CC.Mem.load CC.Mptr m entry 8 = some (.Vptr table 0))
    (pointer : CC.Mem.load CC.Mptr m table 152 = some (.Vptr cell 0))
    (value : CC.Mem.load .Mint8unsigned m cell 0 = some (.Vint (tag.setWidth 32))) :
    InternalRun ge 15 (.State reader readStmt k e le m)
      (.State reader .Sskip k e (temps le table cell tag) m) := by
  let l1 := le.set Arm64Program._t'131 (.Vptr table 0)
  let l2 := l1.set Arm64Program._t'132 (.Vptr cell 0)
  let l3 := l2.set Arm64Program._t'133 (.Vint (tag.setWidth 32))
  let l4 := l3.set Arm64Program._t'15 (.Vint (tag.setWidth 32))
  have rootReg : l1.get Arm64Program.___a64_l_reg__2 = some (.Vlong 19) := by
    have other : Arm64Program._t'131 ≠ Arm64Program.___a64_l_reg__2 := by decide +kernel
    simpa only [l1,CC.PTree.gso _ _ _ _ other] using hreg
  refine .step (mid := .State reader rest k e le m) trivial (CC.doStep_sound _ _ _ _ ?_) ?_
  · simp only [readStmt,CC.doStep,CC.doEvalExpr,hreg]
    rfl
  refine .step (mid := .State reader normal k e le m) trivial (CC.doStep_sound _ _ _ _ ?_) ?_
  · simp only [rest,CC.doStep,CC.doEvalExpr,hreg]
    rfl
  rw [normal_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [inner_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (root_step e le m
    (.Kseq rootRest (.Kseq copy k)) entry table hentry header)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [rootRest_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (slot_step e l1 m
    (.Kseq slotRest (.Kseq copy k)) table cell (by simp only [l1,CC.PTree.gss]) rootReg pointer)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [slotRest_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (byte_step e l2 m (.Kseq widen (.Kseq copy k)) cell tag
    (by simp only [l2,CC.PTree.gss]) value)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step (mid := .State reader .Sskip (.Kseq copy k) e l4 m) trivial (CC.doStep_sound _ _ _ _ ?_) ?_
  · simp only [widen,CC.doStep,CC.doEvalExpr,l3,CC.PTree.gss]
    rfl
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ ?_) (.refl _)
  simp only [copy,CC.doStep,CC.doEvalExpr,l4,CC.PTree.gss]
  rfl


def finalTemps (le : CC.TempEnv) (table cell : CC.Block) (tag : BitVec 8) : CC.TempEnv :=
  (temps (selectedTemps le) table cell tag).set Arm64Program.___a64_memory_tag (.Vint (tag.setWidth 32))
private theorem tag_mask (tag : BitVec 8) : tag.setWidth 32 &&& (255#32) = tag.setWidth 32 := by
  change tag.setWidth 32 &&& (BitVec.allOnes 8).setWidth 32 = tag.setWidth 32
  rw [← BitVec.setWidth_and,BitVec.and_allOnes]

/-- The genuine tag-loop prefix sets its actual R19 selector. -/
private theorem select (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (hbase : le.get Arm64Program._base = some (.Vlong 19)) :
    InternalRun ge 6 (.State reader Arm64MemcpyReadOffset.tagRest k e le m)
      (.State reader readStmt (cont k) e (selectedTemps le) m) := by
  have tagLoop_source : tagLoop = .Sloop tagBody .Sbreak := rfl
  have body_source : tagBody = .Ssequence regSet tagRest := rfl
  have rest_source : tagRest = .Ssequence readStmt tagCopy := rfl
  rw [source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [tagLoop_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [body_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step (mid := .State reader .Sskip (.Kseq tagRest (.Kloop1 tagBody .Sbreak (.Kseq afterTag k))) e
    (selectedTemps le) m) trivial (CC.doStep_sound _ _ _ _ ?_) ?_
  · simp only [regSet,CC.doStep,CC.doEvalExpr,hbase]
    rfl
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [rest_source]
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

private theorem leave (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (table cell : CC.Block) (tag : BitVec 8) :
    InternalRun ge 5 (.State reader .Sskip (cont k) e (temps (selectedTemps le) table cell tag) m)
      (.State reader afterTag k e (finalTemps le table cell tag) m) := by
  have small : ¬ (8 ≥ 32) := by decide
  have mask : BitVec.allOnes 32 >>> (32-8) = (255#32) := by decide +kernel
  unfold cont
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step (mid := .State reader .Sskip (.Kloop1 tagBody .Sbreak (.Kseq afterTag k)) e
    (finalTemps le table cell tag) m) trivial (CC.doStep_sound _ _ _ _ ?_) ?_
  · simp only [tagCopy,CC.doStep,CC.doEvalExpr,temps,CC.PTree.gss,CC.Cop.semCast,CC.Cop.classifyCast,
      CC.Cop.castIntInt,CC.typeof,CC.tuchar,CC.tuint,CC.typeconv,CC.removeAttributes,CC.tattr,
      CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,small,ite_false,mask,tag_mask,finalTemps]
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))

/-- The actual R19 selector/guards, current header/table152/tag-byte loads
and original casts/loop exits execute26 steps in the caller linked world. -/
theorem complete (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (entry table cell : CC.Block) (tag : BitVec 8)
    (hentry : le.get Arm64Program._entry = some (.Vptr entry 0))
    (hbase : le.get Arm64Program._base = some (.Vlong 19))
    (header : CC.Mem.load .Mint64 m entry 8 = some (.Vptr table 0))
    (pointer : CC.Mem.load .Mint64 m table 152 = some (.Vptr cell 0))
    (value : CC.Mem.load .Mint8unsigned m cell 0 = some (.Vint (tag.setWidth 32))) :
    InternalRun ge 26 (.State reader Arm64MemcpyReadOffset.tagRest k e le m)
      (.State reader Arm64MemcpyReadTag.afterTag k e (finalTemps le table cell tag) m) := by
  have actual := read e (selectedTemps le) m (cont k) entry table cell tag
    (by simpa +decide only [selectedTemps,CC.PTree.gso] using hentry)
    (by simp only [selectedTemps,CC.PTree.gss]) header pointer value
  exact ((select e le m k hbase).trans actual).trans (leave e le m k table cell tag)

theorem kept (le : CC.TempEnv) (table cell : CC.Block) (tag : BitVec 8) (key : CC.Ident)
    (src : Arm64Program.___a64_memory_tag ≠ key)
    (t2 : Arm64Program._t'15 ≠ key) (t204 : Arm64Program._t'133 ≠ key)
    (t203 : Arm64Program._t'132 ≠ key) (t202 : Arm64Program._t'131 ≠ key)
    (reg : Arm64Program.___a64_l_reg__2 ≠ key) :
    (finalTemps le table cell tag).get key = le.get key := by
  simp only [finalTemps,temps,selectedTemps,
    CC.PTree.gso _ _ _ _ src,CC.PTree.gso _ _ _ _ t2,CC.PTree.gso _ _ _ _ t204,
    CC.PTree.gso _ _ _ _ t203,CC.PTree.gso _ _ _ _ t202,CC.PTree.gso _ _ _ _ reg]

theorem observations (le : CC.TempEnv) (table cell : CC.Block) (tag : BitVec 8) :
    (finalTemps le table cell tag).get Arm64Program._entry = le.get Arm64Program._entry ∧
    (finalTemps le table cell tag).get Arm64Program.___a64_memory_off = le.get Arm64Program.___a64_memory_off ∧
    (finalTemps le table cell tag).get Arm64Program.___a64_memory_tag = some (.Vint (tag.setWidth 32)) := by
  refine ⟨kept le table cell tag _ (by decide) (by decide) (by decide) (by decide) (by decide) (by decide),
    kept le table cell tag _ (by decide) (by decide) (by decide) (by decide) (by decide) (by decide),?_⟩
  exact CC.PTree.gss _ _ _


private structure ChoiceParts where
  loop : CC.Stmt
  body : CC.Stmt
  choose : CC.Stmt
  first : CC.Stmt
  second : CC.Stmt
  copy : CC.Stmt

private def choiceParts : ChoiceParts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor 2 do throwError "actual source choice changed"
      pure node.getAppArgs
    let outer ← peel (← Lean.Elab.Term.elabTerm (← `(Arm64MemcpyReadTag.afterTag)) none) ``CC.Stmt.Ssequence
    let loop ← peel outer[0]! ``CC.Stmt.Sloop
    let body ← peel loop[0]! ``CC.Stmt.Ssequence
    let choose ← peel body[0]! ``CC.Stmt.Ssequence
    Lean.Elab.Tactic.closeMainGoal `original_r19_width8_choice
      (← Lean.Meta.mkAppM ``ChoiceParts.mk #[outer[0]!,loop[0]!,body[0]!,choose[0]!,choose[1]!,body[1]!])

private def choiceLoop : CC.Stmt := by run_tac cachePart (← `(choiceParts.loop))
private def choiceBody : CC.Stmt := by run_tac cachePart (← `(choiceParts.body))
private def choose : CC.Stmt := by run_tac cachePart (← `(choiceParts.choose))
private def first : CC.Stmt := by run_tac cachePart (← `(choiceParts.first))
private def second : CC.Stmt := by run_tac cachePart (← `(choiceParts.second))
private def choiceCopy : CC.Stmt := by run_tac cachePart (← `(choiceParts.copy))
private theorem choice_source : Arm64MemcpyReadTag.afterTag =
    .Ssequence choiceLoop Arm64MemcpyReadSelect.afterSelect := rfl
private theorem choice_loop : choiceLoop = .Sloop choiceBody .Sbreak := rfl
private theorem choice_body : choiceBody = .Ssequence choose choiceCopy := rfl
private theorem choice_choose : choose = .Ssequence first second := rfl

def choiceTemps (le : CC.TempEnv) : CC.TempEnv :=
  (((le.set Arm64Program._t'18 (.Vint 0)).set Arm64Program._t'17 (.Vint 1)).set
    Arm64Program.___kprog_a64_md_src (.Vint 1)).set Arm64Program.___a64_memory_source (.Vint 1)

/-- The actual non-stack arm additionally tests tag1 AND width8. These real
nineteen transitions retain both tests; the old stack fourteen-step arm is not
transported to this call. -/
theorem source_choice (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (hbase : le.get Arm64Program._base = some (.Vlong 19))
    (htag : le.get Arm64Program.___a64_memory_tag = some (.Vint 1))
    (hwidth : le.get Arm64Program._width = some (.Vint 8)) :
    InternalRun ge 19 (.State reader Arm64MemcpyReadTag.afterTag k e le m)
      (.State reader Arm64MemcpyReadSelect.afterSelect k e (choiceTemps le) m) := by
  apply internalRun_of_steps
  all_goals simp +decide [InternalPath,InternalState,steps,choice_source,choice_loop,choice_body,choice_choose,
    first,second,choiceCopy,choiceTemps,CC.doStep,CC.doEvalExpr,hbase,htag,hwidth,CC.PTree.gss,CC.PTree.gso,
    CC.Cop.semBinaryOperation,CC.Cop.semCmp,CC.Cop.classifyCmp,CC.Cop.semBinarith,CC.Cop.classifyBinarith,
    CC.Cop.binarithType,CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,
    CC.Cop.boolVal,CC.Cop.classifyBool,CC.Val.ofBool,CC.Val.Vtrue,CC.Val.Vfalse,
    CC.typeof,CC.typeconv,CC.removeAttributes,CC.tattr,CC.tuchar,CC.tuint,CC.tint,CC.tulong,CC.tbool,CC.Archi.ptr64,
    CC.Integers.Int.repr,CC.Integers.MI.repr,CC.Integers.Int.eq,CC.Integers.MI.eq,CC.Integers.Int64.cmpu,
    CC.Integers.Int.cmpu,CC.Integers.MI.cmpu,CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,
    CC.Integers.Int.zero,CC.Integers.MI.zero,CC.E0,CC.Eapp,List.nil_append]
  all_goals repeat' apply And.intro
  all_goals first | rfl | trivial

def resultTemps (le : CC.TempEnv) (table cell flag : CC.Block) (kind : BitVec 8) : CC.TempEnv :=
  Arm64CiliumCallerXDPReadRoute.temps (choiceTemps (finalTemps le table cell 1)) flag kind

/-- Actual tag26 + original width8 choice19 + current-XDP-flag route12.
Every load is from the SAME current heap, and the selected body retains its
original reader result/outer-loop continuation. -/
theorem to_selected (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (entry table cell flag : CC.Block) (kind : BitVec 8) (nonzero : kind ≠ (0#8))
    (hentry : le.get Arm64Program._entry = some (.Vptr entry 0))
    (hbase : le.get Arm64Program._base = some (.Vlong 19))
    (hwidth : le.get Arm64Program._width = some (.Vint 8))
    (header : CC.Mem.load .Mint64 m entry 8 = some (.Vptr table 0))
    (pointer : CC.Mem.load .Mint64 m table 152 = some (.Vptr cell 0))
    (value : CC.Mem.load .Mint8unsigned m cell 0 = some (.Vint 1))
    (flagHeader : CC.Mem.load .Mint64 m entry 696 = some (.Vptr flag 0))
    (flagValue : CC.Mem.load .Mint8unsigned m flag 0 = some (.Vint (kind.setWidth 32))) :
    InternalRun ge 57 (.State reader Arm64MemcpyReadOffset.tagRest k e le m)
      (.State reader Arm64CiliumCallerXDPReadRoute.selected (.Kseq Arm64CiliumCallerXDPReadRoute.result k)
        e (resultTemps le table cell flag kind) m) := by
  have baseKept := (kept le table cell 1 Arm64Program._base (by decide) (by decide) (by decide)
    (by decide) (by decide) (by decide)).trans hbase
  have widthKept := (kept le table cell 1 Arm64Program._width (by decide) (by decide) (by decide)
    (by decide) (by decide) (by decide)).trans hwidth
  have entryKept := (kept le table cell 1 Arm64Program._entry (by decide) (by decide) (by decide)
    (by decide) (by decide) (by decide)).trans hentry
  have selectedEntry : (choiceTemps (finalTemps le table cell 1)).get Arm64Program._entry = some (.Vptr entry 0) := by
    simpa +decide only [choiceTemps,CC.PTree.gso] using entryKept
  have currentTag : (finalTemps le table cell 1).get Arm64Program.___a64_memory_tag = some (.Vint 1) := by
    simp only [finalTemps,CC.PTree.gss]
    rfl
  have selectedTag : (choiceTemps (finalTemps le table cell 1)).get Arm64Program.___a64_memory_tag = some (.Vint 1) := by
    simpa +decide only [choiceTemps,CC.PTree.gso] using currentTag
  have tagRun := complete e le m k entry table cell 1 hentry hbase header pointer value
  have choiceRun := source_choice e (finalTemps le table cell 1) m k baseKept
    (by simp only [finalTemps,CC.PTree.gss];rfl) widthKept
  have routeRun := Arm64CiliumCallerXDPReadRoute.execute e (choiceTemps (finalTemps le table cell 1)) m k
    entry flag kind nonzero selectedEntry selectedTag flagHeader flagValue
  exact (tagRun.trans choiceRun).trans routeRun

/-- Every original live input survives the SAME tag, choice and flag setters. -/
theorem input_kept (le : CC.TempEnv) (table cell flag : CC.Block) (kind : BitVec 8)
    (key : CC.Ident) (member : key ∈ [Arm64Program._entry,Arm64Program._base,
      Arm64Program._width,Arm64Program.___a64_memory_off]) :
    (resultTemps le table cell flag kind).get key = le.get key := by
  simp only [List.mem_cons,List.not_mem_nil,or_false] at member
  rcases member with rfl | rfl | rfl | rfl
  all_goals
    unfold resultTemps
    rw [Arm64CiliumCallerXDPReadRoute.kept _ _ _ _ (by decide) (by decide) (by decide)]
    simpa +decide only [choiceTemps,CC.PTree.gso] using
      kept le table cell 1 _ (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)

/-- Actual BEFORE-call resources. Only blocks read by the source need to
precede the new reader frame; ctx is passed unchanged to the real FFI. -/
structure Resources (m : CC.Mem) (entry tagTable tagCell table cell helper flag ctx : CC.Block)
    (origin : CC.Integers.Ptrofs) (kind : BitVec 8) : Prop where
  tagHeader : CC.Mem.load .Mint64 m entry 8 = some (.Vptr tagTable 0)
  tagPointer : CC.Mem.load .Mint64 m tagTable 152 = some (.Vptr tagCell 0)
  tagValue : CC.Mem.load .Mint8unsigned m tagCell 0 = some (.Vint 1)
  flagHeader : CC.Mem.load .Mint64 m entry 696 = some (.Vptr flag 0)
  flagValue : CC.Mem.load .Mint8unsigned m flag 0 = some (.Vint (kind.setWidth 32))
  rootRead : CC.Mem.load .Mint64 m entry 0 = some (.Vptr table 0)
  slotRead : CC.Mem.load .Mint64 m table 152 = some (.Vptr cell 0)
  wordRead : CC.Mem.load .Mint64 m cell 0 = some (.Vptr ctx origin)
  helperHeader : CC.Mem.load .Mint64 m entry 680 = some (.Vptr helper 0)
  helperRead : CC.Mem.load .Mint64 m helper 0 = some (.Vptr ctx origin)

/-- Derive the current reads after the SAME actual reader allocation. No
post-allocation table or successful-reader resource is supplied as an oracle. -/
theorem allocated_resources (before : CC.Mem)
    (entry tagTable tagCell table cell helper flag ctx : CC.Block)
    (origin : CC.Integers.Ptrofs) (kind : BitVec 8)
    (live : ∀ block ∈ [entry,tagTable,tagCell,table,cell,helper,flag],block.toNat < before.nextblock.toNat)
    (reads : Resources before entry tagTable tagCell table cell helper flag ctx origin kind) :
    Resources (Arm64CiliumCallerXDPReaderEntry.allocation before).2
      entry tagTable tagCell table cell helper flag ctx origin kind := by
  have frame := (FrameBelow.allocVariables (Arm64CiliumCallerXDPReaderEntry.allocated before)
    before.nextblock (Nat.le_refl _)).2
  have same (chunk : CC.Chunk) (block : CC.Block) (ofs : Int)
      (member : block ∈ [entry,tagTable,tagCell,table,cell,helper,flag]) :
      CC.Mem.load chunk (Arm64CiliumCallerXDPReaderEntry.allocation before).2 block ofs =
        CC.Mem.load chunk before block ofs := FrameBelow.load frame chunk block ofs (live block member)
  constructor
  · exact (same _ _ _ (by simp)).trans reads.tagHeader
  · exact (same _ _ _ (by simp)).trans reads.tagPointer
  · exact (same _ _ _ (by simp)).trans reads.tagValue
  · exact (same _ _ _ (by simp)).trans reads.flagHeader
  · exact (same _ _ _ (by simp)).trans reads.flagValue
  · exact (same _ _ _ (by simp)).trans reads.rootRead
  · exact (same _ _ _ (by simp)).trans reads.slotRead
  · exact (same _ _ _ (by simp)).trans reads.wordRead
  · exact (same _ _ _ (by simp)).trans reads.helperHeader
  · exact (same _ _ _ (by simp)).trans reads.helperRead

/-- The SAME original R19/width8 invocation, actual current input reads and
recorded callback outcome execute all the way from Callstate to true return.
Thirteen local frees are derived from their real current Freeable ranges.
The actual callback trace and arbitrary supplied heap remain visible. -/
theorem invoke (before supplied : CC.Mem) (which : Bool) (k : CC.Cont)
    (entry tagTable tagCell table cell helper flag ctx result : CC.Block)
    (origin resultOfs : CC.Integers.Ptrofs) (kind : BitVec 8) (trace : CC.Trace)
    (nonzero : kind ≠ (0#8))
    (live : ∀ block ∈ [entry,tagTable,tagCell,table,cell,helper,flag],block.toNat < before.nextblock.toNat)
    (reads : Resources before entry tagTable tagCell table cell helper flag ctx origin kind)
    (outcome : CC.externalCall Arm64CiliumCallerContext.effect ge.genv_genv.toSenv
      [.Vptr ctx origin,.Vint (0#32),.Vint (CC.Integers.Int.repr (Arm64CiliumCallerContext.inputOffset which))]
      (Arm64CiliumCallerXDPReaderEntry.allocation before).2 trace (.Vptr result resultOfs) supplied)
    (owned : ∀ id value,(Arm64CiliumCallerXDPReaderEntry.allocation before).1.get id = some value →
      CC.Mem.rangePerm supplied value.1 0 (CC.sizeof ge.genv_cenv value.2) .Cur .Freeable = true) :
    ∃ after,Arm64CiliumCallerXDPReaderReturn.Released before supplied after
        (Arm64CiliumCallerXDPReaderEntry.allocation before).1 ∧
      CC.Star (CC.Step2 ge)
        (.Callstate (.Internal reader) (Arm64CiliumCallerXDPReaderEntry.arguments entry
          (CC.Integers.Int64.repr (Arm64CiliumCallerContext.offset which))) k before) trace
        (.Returnstate (.Vptr result resultOfs) (CC.callCont k) after) := by
  let extra := CC.Integers.Int64.repr (Arm64CiliumCallerContext.offset which)
  let initial := Arm64MemcpyReadOffset.temps (Arm64CiliumCallerXDPReaderEntry.initialTemps entry extra) extra
  let ready := resultTemps initial tagTable tagCell flag kind
  obtain ⟨entryRun,inputs,entered,frame⟩ := Arm64CiliumCallerXDPReaderEntry.execute before entry extra k
  have current := allocated_resources before entry tagTable tagCell table cell helper flag ctx origin kind live reads
  have tagRun := to_selected (Arm64CiliumCallerXDPReaderEntry.allocation before).1 initial
    (Arm64CiliumCallerXDPReaderEntry.allocation before).2 (Arm64MemcpyReadSource.outerCont k)
    entry tagTable tagCell flag kind nonzero inputs.entryRead inputs.base inputs.width
    current.tagHeader current.tagPointer current.tagValue current.flagHeader current.flagValue
  have readyEntry : ready.get Arm64Program._entry = some (.Vptr entry 0) :=
    (input_kept initial tagTable tagCell flag kind _ (by simp)).trans inputs.entryRead
  have readyBase : ready.get Arm64Program._base = some (.Vlong 19) :=
    (input_kept initial tagTable tagCell flag kind _ (by simp)).trans inputs.base
  have readyWidth : ready.get Arm64Program._width = some (.Vint 8) :=
    (input_kept initial tagTable tagCell flag kind _ (by simp)).trans inputs.width
  have readyOffset : ready.get Arm64Program.___a64_memory_off = some (.Vlong extra) :=
    (input_kept initial tagTable tagCell flag kind _ (by simp)).trans inputs.offsetRead
  obtain ⟨after,released,returned⟩ := Arm64CiliumCallerXDPReaderReturn.execute entered which ready
    (Arm64CiliumCallerXDPReaderEntry.allocation before).2 supplied k entry table cell helper ctx result
    origin resultOfs trace readyEntry readyBase readyOffset readyWidth current.rootRead current.slotRead
    current.wordRead current.helperHeader current.helperRead outcome owned
  refine ⟨after,released,?_⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append] using
    star_trans (entryRun.trans tagRun).sound returned

end KProgFormal.ClightRefinement.Arm64CiliumCallerXDPReaderTag
