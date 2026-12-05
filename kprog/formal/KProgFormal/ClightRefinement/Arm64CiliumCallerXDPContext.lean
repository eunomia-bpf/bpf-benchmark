import KProgFormal.ClightRefinement.Arm64CiliumCallerXDPReadRoute

set_option Elab.async false

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerXDPContext
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64MemcpyReadCall (reader)

private structure Parts where
  pointerLoop : CC.Stmt
  afterPointer : CC.Stmt
  offsetPart : CC.Stmt
  offsetRest : CC.Stmt
  root : CC.Stmt
  load : CC.Stmt
  calculate : CC.Stmt
  contextTail : CC.Stmt
  contextPart : CC.Stmt
  contextRoot : CC.Stmt
  contextLoad : CC.Stmt
  afterContext : CC.Stmt

private def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let actual ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless actual.isAppOfArity ctor arity do throwError "actual selected XDP context source changed"
      pure actual.getAppArgs
    let loop ← peel (← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerXDPReadRoute.selected)) none) ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let afterPointer ← peel body[1]! ``CC.Stmt.Ssequence 2
    let offsetPart ← peel afterPointer[0]! ``CC.Stmt.Ssequence 2
    let offsetRest ← peel offsetPart[1]! ``CC.Stmt.Ssequence 2
    let contextTail ← peel afterPointer[1]! ``CC.Stmt.Ssequence 2
    let contextPart ← peel contextTail[0]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_selected_xdp_context_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[body[0]!,body[1]!,afterPointer[0]!,offsetPart[1]!,offsetPart[0]!,offsetRest[0]!,offsetRest[1]!,afterPointer[1]!,contextTail[0]!,contextPart[0]!,contextPart[1]!,contextTail[1]!])

private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_xdp_context_part
    (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))

def pointerLoop : CC.Stmt := by run_tac cache (← `(parts.pointerLoop))
def afterPointer : CC.Stmt := by run_tac cache (← `(parts.afterPointer))
private def offsetPart : CC.Stmt := by run_tac cache (← `(parts.offsetPart))
private def offsetRest : CC.Stmt := by run_tac cache (← `(parts.offsetRest))
private def root : CC.Stmt := by run_tac cache (← `(parts.root))
private def load : CC.Stmt := by run_tac cache (← `(parts.load))
private def calculate : CC.Stmt := by run_tac cache (← `(parts.calculate))
private def contextTail : CC.Stmt := by run_tac cache (← `(parts.contextTail))
private def contextPart : CC.Stmt := by run_tac cache (← `(parts.contextPart))
private def contextRoot : CC.Stmt := by run_tac cache (← `(parts.contextRoot))
private def contextLoad : CC.Stmt := by run_tac cache (← `(parts.contextLoad))
def afterContext : CC.Stmt := by run_tac cache (← `(parts.afterContext))

theorem source : Arm64CiliumCallerXDPReadRoute.selected =
    .Sloop (.Ssequence pointerLoop afterPointer) .Sbreak := rfl
private theorem after_source : afterPointer = .Ssequence offsetPart contextTail := rfl
private theorem offset_source : offsetPart = .Ssequence root offsetRest := rfl
private theorem rest_source : offsetRest = .Ssequence load calculate := rfl
private theorem tail_source : contextTail = .Ssequence contextPart afterContext := rfl
private theorem context_source : contextPart = .Ssequence contextRoot contextLoad := rfl

private noncomputable def composite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerLinkedHeaderTailSource.layout
    let lookup := info.type.getAppArgs[0]!
    unless lookup.isAppOfArity ``Eq 3 do throwError "linked entry lookup changed"
    let rhs := lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "linked entry composite absent"
    Lean.Elab.Tactic.closeMainGoal `actual_linked_entry_composite rhs.getAppArgs[1]!

private theorem context_field : (Arm64CiliumCallerHeaderTailSource.site 10).field =
    Arm64Program._helper_context := by decide +kernel
private theorem layout :
    ge.genv_cenv.get Arm64Program._kprog_arm64_entry = some composite ∧
    CC.fieldOffset ge.genv_cenv Arm64Program._helper_context composite.co_members = .OK (680,.Full) := by
  refine ⟨Arm64CiliumCallerLinkedHeaderTailSource.layout.1,?_⟩
  have field := Arm64CiliumCallerLinkedHeaderTailSource.layout.2 10
  rw [context_field] at field
  exact field

/-- The real source uses signed pointer subtraction in units of one byte,
then adds the requested signed offset. No raw address is assigned to undef. -/
def displacement (pointer origin : CC.Integers.Ptrofs) (extra : BitVec 64) : BitVec 64 :=
  CC.Integers.Ptrofs.to_int64 (CC.Integers.Ptrofs.sub pointer origin) + extra

private def rootTemps (le : CC.TempEnv) (helper : CC.Block) : CC.TempEnv :=
  le.set Arm64Program._t'129 (.Vptr helper 0)
private def loadTemps (le : CC.TempEnv) (helper ctx : CC.Block) (origin : CC.Integers.Ptrofs) : CC.TempEnv :=
  (rootTemps le helper).set Arm64Program._t'130 (.Vptr ctx origin)
private def offsetTemps (le : CC.TempEnv) (helper ctx : CC.Block)
    (pointer origin : CC.Integers.Ptrofs) (extra : BitVec 64) : CC.TempEnv :=
  (loadTemps le helper ctx origin).set Arm64Program.___a64_xdp_off (.Vlong (displacement pointer origin extra))
def temps (le : CC.TempEnv) (helper ctx : CC.Block)
    (pointer origin : CC.Integers.Ptrofs) (extra : BitVec 64) : CC.TempEnv :=
  ((offsetTemps le helper ctx pointer origin extra).set Arm64Program._t'128 (.Vptr helper 0)).set
    Arm64Program.___a64_xdp_ctx (.Vptr ctx origin)

private theorem root_step (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (entry helper : CC.Block)
    (hentry : le.get Arm64Program._entry = some (.Vptr entry 0))
    (read : CC.Mem.load .Mint64 m entry 680 = some (.Vptr helper 0)) :
    CC.doStep ge (.State reader root k e le m) =
      some (CC.E0,.State reader .Sskip k e (rootTemps le helper) m) := by
  simp only [root,CC.doStep,CC.doEvalExpr,CC.doEvalLvalue,hentry,CC.lvalOfField,layout.1,layout.2,
    CC.typeof,CC.tptr,CC.tvoid,CC.typeconv,CC.removeAttributes,CC.tattr,
    CC.doDerefLoc,CC.accessMode,CC.Mptr,CC.Archi.ptr64,CC.Integers.Ptrofs.add,CC.Integers.MI.add,
    CC.Integers.Ptrofs.unsigned,CC.Integers.MI.unsigned,CC.Mem.loadv,ite_true]
  have offset : (((((0 : CC.Integers.Ptrofs) + CC.Integers.Ptrofs.repr 680).toNat) : Nat) : Int) = 680 := by decide +kernel
  rw [offset,read]
  rfl

private theorem load_step (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (helper ctx : CC.Block) (origin : CC.Integers.Ptrofs)
    (read : CC.Mem.load .Mint64 m helper 0 = some (.Vptr ctx origin)) :
    CC.doStep ge (.State reader load k e (rootTemps le helper) m) =
      some (CC.E0,.State reader .Sskip k e (loadTemps le helper ctx origin) m) := by
  simp only [load,CC.doStep,CC.doEvalExpr,rootTemps,CC.PTree.gss,CC.doDerefLoc,CC.accessMode,
    CC.typeof,CC.tptr,CC.tvoid,CC.tattr,CC.Mem.loadv,CC.Mptr,CC.Archi.ptr64,ite_true,
    CC.Integers.Ptrofs.unsigned,CC.Integers.MI.unsigned]
  change (match CC.Mem.load .Mint64 m helper 0 with
    | some value => some (CC.E0,CC.State.State reader .Sskip k e
      ((rootTemps le helper).set Arm64Program._t'130 value) m)
    | none => none) = _
  rw [read]
  rfl

private theorem calculate_step (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (helper ctx : CC.Block) (pointer origin : CC.Integers.Ptrofs) (extra : BitVec 64)
    (hptr : le.get Arm64Program.___a64_xdp_pointer = some (.Vptr ctx pointer))
    (hoff : le.get Arm64Program.___a64_memory_off = some (.Vlong extra)) :
    CC.doStep ge (.State reader calculate k e (loadTemps le helper ctx origin) m) =
      some (CC.E0,.State reader .Sskip k e (offsetTemps le helper ctx pointer origin extra) m) := by
  have ptr : (loadTemps le helper ctx origin).get Arm64Program.___a64_xdp_pointer = some (.Vptr ctx pointer) := by
    simpa only [loadTemps,rootTemps,CC.PTree.gso _ _ _ _ (by decide +kernel : Arm64Program._t'130 ≠ Arm64Program.___a64_xdp_pointer),CC.PTree.gso _ _ _ _ (by decide +kernel : Arm64Program._t'129 ≠ Arm64Program.___a64_xdp_pointer)] using hptr
  have off : (loadTemps le helper ctx origin).get Arm64Program.___a64_memory_off = some (.Vlong extra) := by
    simpa only [loadTemps,rootTemps,CC.PTree.gso _ _ _ _ (by decide +kernel : Arm64Program._t'130 ≠ Arm64Program.___a64_memory_off),CC.PTree.gso _ _ _ _ (by decide +kernel : Arm64Program._t'129 ≠ Arm64Program.___a64_memory_off)] using hoff
  have loaded : (loadTemps le helper ctx origin).get Arm64Program._t'130 = some (.Vptr ctx origin) := CC.PTree.gss _ _ _
  have oneByte : (1 : Int) ≤ CC.Integers.MI.modulus 64 / 2 - 1 := by decide +kernel
  simp [calculate,CC.doStep,CC.doEvalExpr,ptr,off,loaded,
    CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.semBinaryOperation,CC.Cop.semSub,CC.Cop.classifySub,
    CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,
    CC.typeof,CC.typeconv,CC.removeAttributes,CC.tptr,CC.tvoid,CC.tuchar,CC.tlong,CC.tulong,CC.tattr,
    CC.sizeof,CC.alignof,CC.Archi.ptr64,CC.Val.Vptrofs,CC.Integers.Ptrofs.sub,
    CC.Integers.Ptrofs.repr,CC.Integers.Int64.add,CC.Integers.MI.sub,CC.Integers.MI.repr,
    CC.Integers.MI.divs,CC.Integers.MI.add,CC.Integers.Ptrofs.max_signed,
    CC.Integers.MI.max_signed,CC.Integers.MI.half_modulus,CC.Archi.ptrWordsize,displacement,offsetTemps,oneByte]

private theorem context_root_step (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (entry helper : CC.Block)
    (hentry : le.get Arm64Program._entry = some (.Vptr entry 0))
    (read : CC.Mem.load .Mint64 m entry 680 = some (.Vptr helper 0)) :
    CC.doStep ge (.State reader contextRoot k e le m) =
      some (CC.E0,.State reader .Sskip k e (le.set Arm64Program._t'128 (.Vptr helper 0)) m) := by
  simp only [contextRoot,CC.doStep,CC.doEvalExpr,CC.doEvalLvalue,hentry,CC.lvalOfField,layout.1,layout.2,
    CC.typeof,CC.tptr,CC.tvoid,CC.typeconv,CC.removeAttributes,CC.tattr,
    CC.doDerefLoc,CC.accessMode,CC.Mptr,CC.Archi.ptr64,CC.Integers.Ptrofs.add,CC.Integers.MI.add,
    CC.Integers.Ptrofs.unsigned,CC.Integers.MI.unsigned,CC.Mem.loadv,ite_true]
  have offset : (((((0 : CC.Integers.Ptrofs) + CC.Integers.Ptrofs.repr 680).toNat) : Nat) : Int) = 680 := by decide +kernel
  rw [offset,read]

private theorem context_load_step (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (helper ctx : CC.Block) (origin : CC.Integers.Ptrofs)
    (read : CC.Mem.load .Mint64 m helper 0 = some (.Vptr ctx origin)) :
    CC.doStep ge (.State reader contextLoad k e (le.set Arm64Program._t'128 (.Vptr helper 0)) m) =
      some (CC.E0,.State reader .Sskip k e
        ((le.set Arm64Program._t'128 (.Vptr helper 0)).set Arm64Program.___a64_xdp_ctx (.Vptr ctx origin)) m) := by
  simp only [contextLoad,CC.doStep,CC.doEvalExpr,CC.PTree.gss,CC.doDerefLoc,CC.accessMode,
    CC.typeof,CC.tptr,CC.tvoid,CC.tattr,CC.Mem.loadv,CC.Mptr,CC.Archi.ptr64,ite_true,
    CC.Integers.Ptrofs.unsigned,CC.Integers.MI.unsigned]
  change (match CC.Mem.load .Mint64 m helper 0 with
    | some value => some (CC.E0,CC.State.State reader .Sskip k e
      ((le.set Arm64Program._t'128 (CC.Val.Vptr helper 0)).set Arm64Program.___a64_xdp_ctx value) m)
    | none => none) = _
  rw [read]

/-- The original selected body enters its actual pointer loop. This theorem
does not assume or assert that the pointer loop has completed. -/
theorem enter (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) :
    InternalRun ge 2 (.State reader Arm64CiliumCallerXDPReadRoute.selected k e le m)
      (.State reader pointerLoop
        (.Kseq afterPointer (.Kloop1 (.Ssequence pointerLoop afterPointer) .Sbreak k)) e le m) := by
  rw [source]
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))

/-- Execute the genuine source point AFTER the pointer loop: both actual
helper-context reads, imported pointer subtraction and signed offset addition.
Reaching this source point from the pointer loop remains a separate proof. -/
theorem after_pointer (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (entry helper ctx : CC.Block) (pointer origin : CC.Integers.Ptrofs) (extra : BitVec 64)
    (hentry : le.get Arm64Program._entry = some (.Vptr entry 0))
    (hptr : le.get Arm64Program.___a64_xdp_pointer = some (.Vptr ctx pointer))
    (hoff : le.get Arm64Program.___a64_memory_off = some (.Vlong extra))
    (header : CC.Mem.load .Mint64 memory entry 680 = some (.Vptr helper 0))
    (read : CC.Mem.load .Mint64 memory helper 0 = some (.Vptr ctx origin)) :
    InternalRun ge 15 (.State reader afterPointer k e le memory)
      (.State reader afterContext k e (temps le helper ctx pointer origin extra) memory) := by
  have entryKept : (offsetTemps le helper ctx pointer origin extra).get Arm64Program._entry =
      some (.Vptr entry 0) := by
    simpa only [offsetTemps,loadTemps,rootTemps,
      CC.PTree.gso _ _ _ _ (by decide +kernel : Arm64Program.___a64_xdp_off ≠ Arm64Program._entry),
      CC.PTree.gso _ _ _ _ (by decide +kernel : Arm64Program._t'130 ≠ Arm64Program._entry),
      CC.PTree.gso _ _ _ _ (by decide +kernel : Arm64Program._t'129 ≠ Arm64Program._entry)] using hentry
  rw [after_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [offset_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (root_step e le memory _ entry helper hentry header)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [rest_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (load_step e le memory _ helper ctx origin read)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _
    (calculate_step e le memory _ helper ctx pointer origin extra hptr hoff)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [tail_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [context_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _
    (context_root_step e _ memory _ entry helper entryKept header)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (context_load_step e _ memory _ helper ctx origin read)) ?_
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

/-- Current helper/header loads survive the SAME actual first-STR stores.
The context pointer may carry any real source offset in its existing block. -/
theorem after_stores {m supplied : CC.Mem} {locals : Arm64CiliumCallerDefaults.Locals m}
    {storage : Arm64CiliumCallerHeaderTailValues.Storage m} {base original : BitVec 64}
    (stores : Arm64CiliumCallerStoreFrames.Stores (supplied := supplied) locals storage base original)
    (header : Arm64CiliumCallerHeaderSource.Header m) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont)
    (ctx : CC.Block) (pointer origin : CC.Integers.Ptrofs) (extra : BitVec 64)
    (hentry : le.get Arm64Program._entry = some (.Vptr header.block 0))
    (hptr : le.get Arm64Program.___a64_xdp_pointer = some (.Vptr ctx pointer))
    (hoff : le.get Arm64Program.___a64_memory_off = some (.Vlong extra))
    (headerRead : CC.Mem.load .Mint64 supplied header.block 680 = some (.Vptr (storage.block 3) 0))
    (helperRead : CC.Mem.load .Mint64 supplied (storage.block 3) 0 = some (.Vptr ctx origin)) :
    InternalRun ge 15 (.State reader afterPointer k e le stores.tags.after)
      (.State reader afterContext k e (temps le (storage.block 3) ctx pointer origin extra) stores.tags.after) := by
  apply after_pointer e le stores.tags.after k header.block (storage.block 3) ctx pointer origin extra hentry hptr hoff
  · exact (Arm64CiliumCallerStoreFrames.header_frame stores header .Mint64 680).trans headerRead
  · exact (Arm64CiliumCallerStoreFrames.bound_frame stores (storage.binding 3)
      (by decide +kernel : Arm64CiliumCallerStoreFrames.Unwritten
        (Arm64CiliumCallerHeaderTailValues.localName 3)) .Mint64 0).trans helperRead

end KProgFormal.ClightRefinement.Arm64CiliumCallerXDPContext
