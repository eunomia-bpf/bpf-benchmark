import KProgFormal.ClightRefinement.Arm64CiliumCallerXDPContext

set_option Elab.async false
set_option linter.unusedSimpArgs false

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerXDPPointer
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64MemcpyReadCall (reader)
open Arm64CiliumCallerXDPContext (pointerLoop afterPointer)

/-- Decode the actual retained word, tying this source selector to its
real R19-based pair load. This is not a native execution or loaded-origin proof. -/
theorem native_context_pair : (Arm64CiliumCallerNativeCode.instruction 8).decoded =
    .LDST (.Reg_pair_signed_offset {opc := 2,V := 0,L := 1,imm7 := 0,Rt2 := 8,Rn := 19,Rt := 9}) := by
  decide +kernel

private structure Parts where
  body : CC.Stmt
  regSet : CC.Stmt
  tail : CC.Stmt
  choice : CC.Stmt
  small : CC.Stmt
  ordinary : CC.Stmt
  inner : CC.Stmt
  cast : CC.Stmt
  setPointer : CC.Stmt
  root : CC.Stmt
  rootRest : CC.Stmt
  slot : CC.Stmt
  slotRest : CC.Stmt
  word : CC.Stmt
  copied : CC.Stmt

private def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual selected XDP pointer source changed"
      pure node.getAppArgs
    let loop ← peel (← Lean.Elab.Term.elabTerm (← `(pointerLoop)) none) ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let tail ← peel body[1]! ``CC.Stmt.Ssequence 2
    let choice ← peel tail[0]! ``CC.Stmt.Sifthenelse 3
    let small ← peel choice[2]! ``CC.Stmt.Sifthenelse 3
    let ordinary ← peel small[1]! ``CC.Stmt.Ssequence 2
    let inner ← peel ordinary[0]! ``CC.Stmt.Ssequence 2
    let rootRest ← peel inner[1]! ``CC.Stmt.Ssequence 2
    let slotRest ← peel rootRest[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_xdp_pointer_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[loop[0]!,body[0]!,body[1]!,tail[0]!,choice[2]!,small[1]!,ordinary[0]!,ordinary[1]!,tail[1]!,inner[0]!,inner[1]!,rootRest[0]!,rootRest[1]!,slotRest[0]!,slotRest[1]!])

private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_xdp_pointer_part
    (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))

private def body : CC.Stmt := by run_tac cache (← `(parts.body))
private def regSet : CC.Stmt := by run_tac cache (← `(parts.regSet))
private def tail : CC.Stmt := by run_tac cache (← `(parts.tail))
private def choice : CC.Stmt := by run_tac cache (← `(parts.choice))
private def small : CC.Stmt := by run_tac cache (← `(parts.small))
private def ordinary : CC.Stmt := by run_tac cache (← `(parts.ordinary))
private def inner : CC.Stmt := by run_tac cache (← `(parts.inner))
private def cast : CC.Stmt := by run_tac cache (← `(parts.cast))
private def setPointer : CC.Stmt := by run_tac cache (← `(parts.setPointer))
private def root : CC.Stmt := by run_tac cache (← `(parts.root))
private def rootRest : CC.Stmt := by run_tac cache (← `(parts.rootRest))
private def slot : CC.Stmt := by run_tac cache (← `(parts.slot))
private def slotRest : CC.Stmt := by run_tac cache (← `(parts.slotRest))
private def word : CC.Stmt := by run_tac cache (← `(parts.word))
private def copied : CC.Stmt := by run_tac cache (← `(parts.copied))

private theorem loop_source : pointerLoop = .Sloop body .Sbreak := rfl
private theorem body_source : body = .Ssequence regSet tail := rfl
private theorem tail_source : tail = .Ssequence choice setPointer := rfl
private theorem ordinary_source : ordinary = .Ssequence inner cast := rfl
private theorem read_source : inner = .Ssequence root rootRest := rfl
private theorem root_rest_source : rootRest = .Ssequence slot slotRest := rfl
private theorem slot_rest_source : slotRest = .Ssequence word copied := rfl

def continuation (k : CC.Cont) : CC.Cont :=
  .Kseq cast (.Kseq setPointer (.Kloop1 body .Sbreak k))
private def regTemps (le : CC.TempEnv) : CC.TempEnv :=
  le.set Arm64Program.___a64_l_reg__3 (.Vlong 19)

/-- The retained context pair-load uses R19. Execute its ACTUAL pointer
selectors in the caller's linked world, retaining their real continuation. -/
theorem enter (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (hbase : le.get Arm64Program._base = some (.Vlong 19)) :
    InternalRun ge 8 (.State reader pointerLoop k e le m)
      (.State reader inner (continuation k) e (regTemps le) m) := by
  apply internalRun_of_steps
  · simp +decide [InternalPath,InternalState,steps,loop_source,body_source,tail_source,ordinary_source,choice,small,regSet,Arm64Program.s_kprog_arm64_program_memory_read_18,
      CC.doStep,CC.doEvalExpr,hbase,CC.PTree.gss,CC.PTree.gso,
      CC.Cop.semBinaryOperation,CC.Cop.semCmp,CC.Cop.semBinarith,CC.Cop.classifyCmp,
      CC.Cop.classifyBinarith,CC.Cop.binarithType,CC.Cop.semCast,CC.Cop.classifyCast,
      CC.Cop.castIntLong,CC.Cop.classifyBool,CC.Cop.boolVal,CC.Val.ofBool,CC.Val.Vtrue,CC.Val.Vfalse,
      CC.typeof,CC.typeconv,CC.removeAttributes,CC.tuchar,CC.tuint,CC.tint,CC.tulong,CC.tattr,CC.Archi.ptr64,
      CC.Integers.Int.cmpu,CC.Integers.Int.cmp,CC.Integers.MI.cmpu,CC.Integers.MI.cmp,
      CC.Integers.Int64.cmpu,CC.Integers.Int64.cmp,CC.Integers.Int.repr,CC.Integers.Int64.repr,
      CC.Integers.MI.repr,CC.Integers.Int.unsigned,CC.Integers.Int64.unsigned,CC.Integers.MI.unsigned,
      CC.Integers.Int.signed,CC.Integers.MI.signed]
  · simp +decide [steps,regTemps,continuation,CC.E0,CC.Eapp,loop_source,body_source,tail_source,ordinary_source,choice,small,regSet,Arm64Program.s_kprog_arm64_program_memory_read_18,
      CC.doStep,CC.doEvalExpr,hbase,CC.PTree.gss,CC.PTree.gso,
      CC.Cop.semBinaryOperation,CC.Cop.semCmp,CC.Cop.semBinarith,CC.Cop.classifyCmp,
      CC.Cop.classifyBinarith,CC.Cop.binarithType,CC.Cop.semCast,CC.Cop.classifyCast,
      CC.Cop.castIntLong,CC.Cop.classifyBool,CC.Cop.boolVal,CC.Val.ofBool,CC.Val.Vtrue,CC.Val.Vfalse,
      CC.typeof,CC.typeconv,CC.removeAttributes,CC.tuchar,CC.tuint,CC.tint,CC.tulong,CC.tattr,CC.Archi.ptr64,
      CC.Integers.Int.cmpu,CC.Integers.Int.cmp,CC.Integers.MI.cmpu,CC.Integers.MI.cmp,
      CC.Integers.Int64.cmpu,CC.Integers.Int64.cmp,CC.Integers.Int.repr,CC.Integers.Int64.repr,
      CC.Integers.MI.repr,CC.Integers.Int.unsigned,CC.Integers.Int64.unsigned,CC.Integers.MI.unsigned,
      CC.Integers.Int.signed,CC.Integers.MI.signed]
    repeat' apply And.intro
    all_goals rfl

private noncomputable def composite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerLinkedHeaderSource.layout
    let lookup := info.type.getAppArgs[0]!
    unless lookup.isAppOfArity ``Eq 3 do throwError "linked entry lookup changed"
    let rhs := lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "linked entry composite absent"
    Lean.Elab.Tactic.closeMainGoal `actual_linked_entry_composite rhs.getAppArgs[1]!
private theorem cells_field : (Arm64CiliumCallerHeaderSource.declaration 0).field =
    Arm64Program._cells := by decide +kernel
private theorem layout :
    ge.genv_cenv.get Arm64Program._kprog_arm64_entry = some composite ∧
    CC.fieldOffset ge.genv_cenv Arm64Program._cells composite.co_members = .OK (0,.Full) := by
  refine ⟨Arm64CiliumCallerLinkedHeaderSource.layout.1,?_⟩
  have field := Arm64CiliumCallerLinkedHeaderSource.layout.2 0
  rw [cells_field] at field
  exact field

private theorem root_step (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (entry table : CC.Block)
    (hentry : le.get Arm64Program._entry = some (.Vptr entry 0))
    (read : CC.Mem.load .Mint64 m entry 0 = some (.Vptr table 0)) :
    CC.doStep ge (.State reader root k e le m) =
      some (CC.E0,.State reader .Sskip k e (le.set Arm64Program._t'131 (.Vptr table 0)) m) := by
  simp only [root,CC.doStep,CC.doEvalExpr,CC.doEvalLvalue,hentry,CC.lvalOfField,layout.1,layout.2,
    CC.typeof,CC.tptr,CC.tuchar,CC.typeconv,CC.removeAttributes,CC.tattr,
    CC.doDerefLoc,CC.accessMode,CC.Mptr,CC.Archi.ptr64,CC.Integers.Ptrofs.add,CC.Integers.MI.add,
    CC.Integers.Ptrofs.unsigned,CC.Integers.MI.unsigned,CC.Mem.loadv,ite_true]
  change (match CC.Mem.load .Mint64 m entry 0 with
    | some value => some (CC.E0,CC.State.State reader .Sskip k e (le.set Arm64Program._t'131 value) m)
    | none => none) = _
  rw [read]

private theorem slot_step (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (table cell : CC.Block)
    (hroot : le.get Arm64Program._t'131 = some (.Vptr table 0))
    (hreg : le.get Arm64Program.___a64_l_reg__3 = some (.Vlong 19))
    (read : CC.Mem.load .Mint64 m table 152 = some (.Vptr cell 0)) :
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
  rw [read]

private noncomputable def unionComposite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerLinkedContextGPR.pointer_layout
    let lookup := info.type.getAppArgs[0]!
    unless lookup.isAppOfArity ``Eq 3 do throwError "actual union lookup changed"
    let rhs := lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "actual union composite absent"
    Lean.Elab.Tactic.closeMainGoal `actual_linked_pointer_union rhs.getAppArgs[1]!

/-- Use the reader export's exact identifiers for simp's discrimination
index. The actual imported linked-layout certificate is reused unchanged. -/
private theorem union_layout :
    ge.genv_cenv.get Arm64Program._arm64_sim_gpr = some unionComposite ∧
    CC.unionFieldOffset ge.genv_cenv Arm64Program._ptr unionComposite.co_members = .OK (0,.Full) := by
  exact Arm64CiliumCallerLinkedContextGPR.pointer_layout

private theorem word_step (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (hcell : le.get Arm64Program._t'132 = some (.Vptr cell 0))
    (read : CC.Mem.load .Mint64 m cell 0 = some (.Vptr ctx ofs)) :
    CC.doStep ge (.State reader word k e le m) =
      some (CC.E0,.State reader .Sskip k e (le.set Arm64Program._t'133 (.Vptr ctx ofs)) m) := by
  simp only [word,CC.doStep,CC.doEvalExpr,CC.doEvalLvalue,hcell,CC.lvalOfField,
    union_layout.1,union_layout.2,
    CC.typeof,CC.tptr,CC.tvoid,CC.tattr,CC.doDerefLoc,CC.accessMode,CC.Mptr,CC.Archi.ptr64,
    CC.Integers.Ptrofs.add,CC.Integers.MI.add,CC.Integers.Ptrofs.unsigned,CC.Integers.MI.unsigned,CC.Mem.loadv,ite_true]
  have offset : (((((0 : CC.Integers.Ptrofs) + CC.Integers.Ptrofs.repr 0).toNat) : Nat) : Int) = 0 := by decide +kernel
  rw [offset,read]

def readTemps (le : CC.TempEnv) (table cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs) : CC.TempEnv :=
  ((((le.set Arm64Program._t'131 (.Vptr table 0)).set Arm64Program._t'132 (.Vptr cell 0)).set
    Arm64Program._t'133 (.Vptr ctx ofs)).set Arm64Program._t'16 (.Vptr ctx ofs))

/-- The real three-load pointer-member path at CURRENT R19 preserves pointer
block and offset, using actual header/table/cell reads, not a final-pointer oracle. -/
theorem read (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (entry table cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (hentry : le.get Arm64Program._entry = some (.Vptr entry 0))
    (hreg : le.get Arm64Program.___a64_l_reg__3 = some (.Vlong 19))
    (rootRead : CC.Mem.load .Mint64 m entry 0 = some (.Vptr table 0))
    (slotRead : CC.Mem.load .Mint64 m table 152 = some (.Vptr cell 0))
    (wordRead : CC.Mem.load .Mint64 m cell 0 = some (.Vptr ctx ofs)) :
    InternalRun ge 10 (.State reader inner k e le m)
      (.State reader .Sskip k e (readTemps le table cell ctx ofs) m) := by
  let l1 := le.set Arm64Program._t'131 (.Vptr table 0)
  let l2 := l1.set Arm64Program._t'132 (.Vptr cell 0)
  let l3 := l2.set Arm64Program._t'133 (.Vptr ctx ofs)
  have reg : l1.get Arm64Program.___a64_l_reg__3 = some (.Vlong 19) := by
    simpa +decide only [l1,CC.PTree.gso] using hreg
  rw [read_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (root_step e le m _ entry table hentry rootRead)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [root_rest_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (slot_step e l1 m _ table cell
    (by simp only [l1,CC.PTree.gss]) reg slotRead)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [slot_rest_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (word_step e l2 m _ cell ctx ofs
    (by simp only [l2,CC.PTree.gss]) wordRead)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ ?_) (.refl _)
  simp only [copied,CC.doStep,CC.doEvalExpr,l3,CC.PTree.gss,CC.Cop.semCast,CC.Cop.classifyCast,
    CC.typeof,CC.typeconv,CC.removeAttributes,CC.tptr,CC.tvoid,CC.tattr,CC.Archi.ptr64]
  rfl

private def finishTemps (le : CC.TempEnv) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) : CC.TempEnv :=
  (le.set Arm64Program._t'16 (.Vptr ctx ofs)).set Arm64Program.___a64_xdp_pointer (.Vptr ctx ofs)
def pointerTemps (le : CC.TempEnv) (table cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs) : CC.TempEnv :=
  finishTemps (readTemps (regTemps le) table cell ctx ofs) ctx ofs

/-- Preserve both actual redundant casts, the pointer assignment and the
real pointer-loop break. Pointer provenance is retained throughout. -/
private theorem finish (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (hptr : le.get Arm64Program._t'16 = some (.Vptr ctx ofs)) :
    InternalRun ge 6 (.State reader .Sskip (continuation k) e le m)
      (.State reader .Sskip k e (finishTemps le ctx ofs) m) := by
  apply internalRun_of_steps
  · simp +decide [InternalPath,InternalState,steps,continuation,cast,setPointer,CC.doStep,CC.doEvalExpr,
      hptr,CC.PTree.gss,CC.PTree.gso,CC.Cop.semCast,CC.Cop.classifyCast,CC.typeof,CC.typeconv,CC.removeAttributes,
      CC.tptr,CC.tvoid,CC.tattr,CC.Archi.ptr64]
  · simp +decide [steps,continuation,cast,setPointer,finishTemps,CC.doStep,CC.doEvalExpr,
      hptr,CC.PTree.gss,CC.PTree.gso,CC.Cop.semCast,CC.Cop.classifyCast,CC.typeof,CC.typeconv,CC.removeAttributes,
      CC.tptr,CC.tvoid,CC.tattr,CC.Archi.ptr64,CC.E0,CC.Eapp,List.nil_append]

/-- Execute the complete original R19 pointer loop from its current memory
inputs. No completed loop or successful final pointer is a premise. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (entry table cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (hentry : le.get Arm64Program._entry = some (.Vptr entry 0))
    (hbase : le.get Arm64Program._base = some (.Vlong 19))
    (rootRead : CC.Mem.load .Mint64 m entry 0 = some (.Vptr table 0))
    (slotRead : CC.Mem.load .Mint64 m table 152 = some (.Vptr cell 0))
    (wordRead : CC.Mem.load .Mint64 m cell 0 = some (.Vptr ctx ofs)) :
    InternalRun ge 24 (.State reader pointerLoop k e le m)
      (.State reader .Sskip k e (pointerTemps le table cell ctx ofs) m) := by
  have entryKept : (regTemps le).get Arm64Program._entry = some (.Vptr entry 0) := by
    simpa +decide only [regTemps,CC.PTree.gso] using hentry
  have actual := read e (regTemps le) m (continuation k) entry table cell ctx ofs entryKept
    (by simp only [regTemps,CC.PTree.gss]) rootRead slotRead wordRead
  have last := finish e (readTemps (regTemps le) table cell ctx ofs) m k ctx ofs
    (by simp only [readTemps,CC.PTree.gss])
  exact (enter e le m k hbase).trans (actual.trans last)

def outer (k : CC.Cont) : CC.Cont :=
  .Kloop1 (.Ssequence pointerLoop afterPointer) .Sbreak k

/-- Enter the selected original XDP body, complete the actual pointer loop,
and reach its real continuation with the SAME derived pointer and heap. -/
theorem selected_prefix (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (entry table cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (hentry : le.get Arm64Program._entry = some (.Vptr entry 0))
    (hbase : le.get Arm64Program._base = some (.Vlong 19))
    (rootRead : CC.Mem.load .Mint64 m entry 0 = some (.Vptr table 0))
    (slotRead : CC.Mem.load .Mint64 m table 152 = some (.Vptr cell 0))
    (wordRead : CC.Mem.load .Mint64 m cell 0 = some (.Vptr ctx ofs)) :
    InternalRun ge 27 (.State reader Arm64CiliumCallerXDPReadRoute.selected k e le m)
      (.State reader afterPointer (outer k) e (pointerTemps le table cell ctx ofs) m) := by
  have first := Arm64CiliumCallerXDPContext.enter e le m k
  have actual := execute e le m (.Kseq afterPointer (outer k)) entry table cell ctx ofs
    hentry hbase rootRead slotRead wordRead
  have last : InternalRun ge 1
      (.State reader .Sskip (.Kseq afterPointer (outer k)) e (pointerTemps le table cell ctx ofs) m)
      (.State reader afterPointer (outer k) e (pointerTemps le table cell ctx ofs) m) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  exact first.trans (actual.trans last)

/-- Compose the SAME completed pointer loop with the actual two helperctx
loads and pointer-offset calculation. The next original context-field effects
remain in afterContext; no external-call result or final memory read is assumed. -/
theorem through_context (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (entry table cell helper ctx : CC.Block) (pointer origin : CC.Integers.Ptrofs) (extra : BitVec 64)
    (hentry : le.get Arm64Program._entry = some (.Vptr entry 0))
    (hbase : le.get Arm64Program._base = some (.Vlong 19))
    (hoff : le.get Arm64Program.___a64_memory_off = some (.Vlong extra))
    (rootRead : CC.Mem.load .Mint64 m entry 0 = some (.Vptr table 0))
    (slotRead : CC.Mem.load .Mint64 m table 152 = some (.Vptr cell 0))
    (wordRead : CC.Mem.load .Mint64 m cell 0 = some (.Vptr ctx pointer))
    (helperHeader : CC.Mem.load .Mint64 m entry 680 = some (.Vptr helper 0))
    (helperRead : CC.Mem.load .Mint64 m helper 0 = some (.Vptr ctx origin)) :
    InternalRun ge 42 (.State reader Arm64CiliumCallerXDPReadRoute.selected k e le m)
      (.State reader Arm64CiliumCallerXDPContext.afterContext (outer k) e
        (Arm64CiliumCallerXDPContext.temps (pointerTemps le table cell ctx pointer) helper ctx pointer origin extra) m) := by
  have entryKept : (pointerTemps le table cell ctx pointer).get Arm64Program._entry =
      some (.Vptr entry 0) := by
    simpa +decide only [pointerTemps,finishTemps,readTemps,regTemps,CC.PTree.gso] using hentry
  have offsetKept : (pointerTemps le table cell ctx pointer).get Arm64Program.___a64_memory_off =
      some (.Vlong extra) := by
    simpa +decide only [pointerTemps,finishTemps,readTemps,regTemps,CC.PTree.gso] using hoff
  have ptr : (pointerTemps le table cell ctx pointer).get Arm64Program.___a64_xdp_pointer =
      some (.Vptr ctx pointer) := by simp only [pointerTemps,finishTemps,CC.PTree.gss]
  exact (selected_prefix e le m k entry table cell ctx pointer hentry hbase rootRead slotRead wordRead).trans
    (Arm64CiliumCallerXDPContext.after_pointer e _ m (outer k) entry helper ctx pointer origin extra
      entryKept ptr offsetKept helperHeader helperRead)

end KProgFormal.ClightRefinement.Arm64CiliumCallerXDPPointer
