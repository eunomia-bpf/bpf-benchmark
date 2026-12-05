import KProgFormal.ClightRefinement.Arm64MemcpyReadSelect
import KProgFormal.ClightRefinement.Arm64CiliumCallerABIMemory

set_option Elab.async false
set_option linter.unusedSimpArgs false

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerXDPReadRoute

open Arm64CiliumCallerLinkedProgram (ge)
open Arm64MemcpyReadCall (reader)

private structure Parts where
  guarded : CC.Stmt
  result : CC.Stmt
  head : CC.Stmt
  stack : CC.Stmt
  branch : CC.Stmt
  selected : CC.Stmt
  root : CC.Stmt
  rest : CC.Stmt
  byte : CC.Stmt
  guard : CC.Stmt
  condition : CC.Expr
  yes : CC.Stmt
  no : CC.Stmt

private def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let actual ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless actual.isAppOfArity ctor arity do
        throwError "original memcpy ABI source changed"
      pure actual.getAppArgs
    -- The flag route precedes the stack-source selection in the current reader.
    let whole ← peel (← Lean.Elab.Term.elabTerm (← `(Arm64MemcpyReadTag.afterTag)) none) ``CC.Stmt.Ssequence 2
    let route ← peel whole[0]! ``CC.Stmt.Ssequence 2
    let branch ← peel route[1]! ``CC.Stmt.Sifthenelse 3
    let head ← peel route[0]! ``CC.Stmt.Ssequence 2
    let rest ← peel head[1]! ``CC.Stmt.Ssequence 2
    let guard ← peel rest[1]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_memory_reader_xdp_read
      (← Lean.Meta.mkAppM ``Parts.mk #[whole[0]!,whole[1]!,route[0]!,branch[2]!,route[1]!,branch[1]!,head[0]!,head[1]!,rest[0]!,rest[1]!,guard[0]!,guard[1]!,guard[2]!])

private def cachePart (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_memory_reader_xdp_part
    (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))

private def guarded : CC.Stmt := by run_tac cachePart (← `(parts.guarded))
def result : CC.Stmt := by run_tac cachePart (← `(parts.result))
private def head : CC.Stmt := by run_tac cachePart (← `(parts.head))
def fallback : CC.Stmt := by run_tac cachePart (← `(parts.stack))
private def branch : CC.Stmt := by run_tac cachePart (← `(parts.branch))
def selected : CC.Stmt := by run_tac cachePart (← `(parts.selected))
private def root : CC.Stmt := by run_tac cachePart (← `(parts.root))
private def rest : CC.Stmt := by run_tac cachePart (← `(parts.rest))
private def byte : CC.Stmt := by run_tac cachePart (← `(parts.byte))
private def guard : CC.Stmt := by run_tac cachePart (← `(parts.guard))
private def condition : CC.Expr := by run_tac cachePart (← `(parts.condition))
private def yes : CC.Stmt := by run_tac cachePart (← `(parts.yes))
private def no : CC.Stmt := by run_tac cachePart (← `(parts.no))

theorem source : Arm64MemcpyReadTag.afterTag = .Ssequence guarded result := rfl
private theorem guarded_source : guarded = .Ssequence head branch := rfl
private theorem head_source : head = .Ssequence root rest := rfl
private theorem rest_source : rest = .Ssequence byte guard := rfl
private theorem guard_source : guard = .Sifthenelse condition yes no := rfl

private noncomputable def entryComposite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerLinkedHeaderTailSource.layout
    let lookup := info.type.getAppArgs[0]!
    unless lookup.isAppOfArity ``Eq 3 do throwError "actual linked entry lookup changed"
    let rhs := lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "actual linked entry composite absent"
    Lean.Elab.Tactic.closeMainGoal `actual_linked_entry_composite rhs.getAppArgs[1]!

private theorem flag_field : (Arm64CiliumCallerHeaderTailSource.site 12).field =
    Arm64Program._is_xdp := by decide +kernel

/-- Reuse the existing linked layout certificate, rather than re-evaluate
thirty preceding members or the complete linked global environment. -/
private theorem layout :
    ge.genv_cenv.get Arm64Program._kprog_arm64_entry = some entryComposite ∧
    CC.fieldOffset ge.genv_cenv Arm64Program._is_xdp entryComposite.co_members = .OK (696,.Full) := by
  refine ⟨Arm64CiliumCallerLinkedHeaderTailSource.layout.1,?_⟩
  have field := Arm64CiliumCallerLinkedHeaderTailSource.layout.2 12
  rw [flag_field] at field
  exact field

private theorem root_step (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (entry flag : CC.Block)
    (hentry : le.get Arm64Program._entry = some (.Vptr entry 0))
    (read : CC.Mem.load CC.Mptr m entry 696 = some (.Vptr flag 0)) :
    CC.doStep ge (.State reader root k e le m) =
      some (CC.E0,.State reader .Sskip k e (le.set Arm64Program._t'136 (.Vptr flag 0)) m) := by
  simp only [root,CC.doStep,CC.doEvalExpr,CC.doEvalLvalue,hentry,CC.lvalOfField,layout.1,layout.2,
    CC.typeof,CC.tptr,CC.tuchar,CC.typeconv,CC.removeAttributes,CC.tattr,
    CC.doDerefLoc,CC.accessMode,CC.Mptr,CC.Archi.ptr64,CC.Integers.Ptrofs.add,CC.Integers.MI.add,
    CC.Integers.Ptrofs.unsigned,CC.Integers.MI.unsigned,CC.Mem.loadv,ite_true]
  have offset : (((((0 : CC.Integers.Ptrofs) + CC.Integers.Ptrofs.repr 696).toNat) : Nat) : Int) = 696 := by decide +kernel
  rw [offset,show CC.Mem.load .Mint64 m entry 696 = some (.Vptr flag 0) from read]

private theorem byte_step (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (flag : CC.Block) (kind : BitVec 8)
    (hptr : le.get Arm64Program._t'136 = some (.Vptr flag 0))
    (read : CC.Mem.load .Mint8unsigned m flag 0 = some (.Vint (kind.setWidth 32))) :
    CC.doStep ge (.State reader byte k e le m) =
      some (CC.E0,.State reader .Sskip k e (le.set Arm64Program._t'137 (.Vint (kind.setWidth 32))) m) := by
  simp only [byte,CC.doStep,CC.doEvalExpr,CC.doEvalLvalue,hptr,CC.doDerefLoc,CC.accessMode,
    CC.typeof,CC.tuchar,CC.tattr,CC.Mem.loadv,CC.Integers.Ptrofs.unsigned,CC.Integers.MI.unsigned]
  change (match CC.Mem.load .Mint8unsigned m flag 0 with
    | some value => some (CC.E0,CC.State.State reader .Sskip k e (le.set Arm64Program._t'137 value) m)
    | none => none) = _
  rw [read]

private def readTemps (le : CC.TempEnv) (flag : CC.Block) (kind : BitVec 8) : CC.TempEnv :=
  (le.set Arm64Program._t'136 (.Vptr flag 0)).set Arm64Program._t'137 (.Vint (kind.setWidth 32))

def temps (le : CC.TempEnv) (flag : CC.Block) (kind : BitVec 8) : CC.TempEnv :=
  (readTemps le flag kind).set Arm64Program._t'68 (.Vint 1)

/-- These three actual setters retain every other caller temporary. -/
theorem kept (le : CC.TempEnv) (flag : CC.Block) (kind : BitVec 8) (key : CC.Ident)
    (conditionOther : Arm64Program._t'68 ≠ key)
    (byteOther : Arm64Program._t'137 ≠ key)
    (pointerOther : Arm64Program._t'136 ≠ key) :
    (temps le flag kind).get key = le.get key := by
  simp only [temps,readTemps,CC.PTree.gso _ _ _ _ conditionOther,
    CC.PTree.gso _ _ _ _ byteOther,CC.PTree.gso _ _ _ _ pointerOther]

private theorem read_prefix (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (entry flag : CC.Block) (kind : BitVec 8)
    (hentry : le.get Arm64Program._entry = some (.Vptr entry 0))
    (header : CC.Mem.load CC.Mptr m entry 696 = some (.Vptr flag 0))
    (value : CC.Mem.load .Mint8unsigned m flag 0 = some (.Vint (kind.setWidth 32))) :
    InternalRun ge 8 (.State reader Arm64MemcpyReadTag.afterTag k e le m)
      (.State reader guard (.Kseq branch (.Kseq result k)) e (readTemps le flag kind) m) := by
  rw [source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [guarded_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [head_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (root_step e le m (.Kseq rest (.Kseq branch (.Kseq result k))) entry flag hentry header)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [rest_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step (mid := .State reader .Sskip (.Kseq guard (.Kseq branch (.Kseq result k))) e (readTemps le flag kind) m)
    trivial (CC.doStep_sound _ _ _ _ (byte_step e (le.set Arm64Program._t'136 (.Vptr flag 0)) m
      (.Kseq guard (.Kseq branch (.Kseq result k))) flag kind (by simp only [CC.PTree.gss]) value)) ?_
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

/-- Execute the real XDP/tag1 arm in the actual caller linked environment.
The current nonzero flag and actual header reads decide the branch; the
selected source body is extracted from the original exported reader. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (entry flag : CC.Block) (kind : BitVec 8) (nonzero : kind ≠ (0#8))
    (hentry : le.get Arm64Program._entry = some (.Vptr entry 0))
    (tagged : le.get Arm64Program.___a64_memory_tag = some (.Vint (1#32)))
    (header : CC.Mem.load CC.Mptr m entry 696 = some (.Vptr flag 0))
    (value : CC.Mem.load .Mint8unsigned m flag 0 = some (.Vint (kind.setWidth 32))) :
    InternalRun ge 12 (.State reader Arm64MemcpyReadTag.afterTag k e le m)
      (.State reader selected (.Kseq result k) e (temps le flag kind) m) := by
  have carried : (readTemps le flag kind).get Arm64Program.___a64_memory_tag = some (.Vint (1#32)) := by
    have byteOther : Arm64Program._t'137 ≠ Arm64Program.___a64_memory_tag := by decide +kernel
    have rootOther : Arm64Program._t'136 ≠ Arm64Program.___a64_memory_tag := by decide +kernel
    simpa only [readTemps,CC.PTree.gso _ _ _ _ byteOther,CC.PTree.gso _ _ _ _ rootOther] using tagged
  have wide : kind.setWidth 32 ≠ (0#32) := by
    intro equal
    have small := congrArg (fun x : BitVec 32 => x.setWidth 8) equal
    exact nonzero (by simpa using small)
  have nz : (kind.setWidth 32 == (0#32)) = false := by simp [wide]
  have finish : InternalRun ge 4
      (.State reader guard (.Kseq branch (.Kseq result k)) e (readTemps le flag kind) m)
      (.State reader selected (.Kseq result k) e (temps le flag kind) m) := by
    rw [guard_source]
    refine .step (mid := .State reader yes (.Kseq branch (.Kseq result k)) e (readTemps le flag kind) m)
      trivial (CC.doStep_sound _ _ _ _ ?_) ?_
    · simp only [condition,CC.doStep,CC.doEvalExpr,readTemps,CC.PTree.gss,CC.typeof,
        CC.Cop.boolVal,CC.Cop.classifyBool,CC.tuchar,CC.typeconv,CC.tint,CC.Integers.Int.eq,CC.Integers.MI.eq,
        CC.Integers.Int.zero,CC.Integers.MI.zero,nz]
      change some (CC.E0,CC.State.State reader
        (if (!(kind.setWidth 32 == (0#32))) = true then yes else no)
        (.Kseq branch (.Kseq result k)) e (readTemps le flag kind) m) = _
      rw [nz]
      rfl
    refine .step (mid := .State reader .Sskip (.Kseq branch (.Kseq result k)) e (temps le flag kind) m)
      trivial (CC.doStep_sound _ _ _ _ ?_) ?_
    · simp only [yes,CC.doStep,CC.doEvalExpr,carried]
      rfl
    refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
    refine .step trivial (CC.doStep_sound _ _ _ _ ?_) (.refl _)
    simp only [branch,CC.doStep,CC.doEvalExpr,temps,CC.PTree.gss]
    rfl
  exact (read_prefix e le m k entry flag kind hentry header value).trans finish

/-- The SAME first-STR source stores preserve the actual flag/header input
reads, so the original XDP branch is still selected from CURRENT resources.
This runs the actual linked reader; no successful final memory read is assumed. -/
theorem after_stores {m supplied : CC.Mem} {locals : Arm64CiliumCallerDefaults.Locals m}
    {storage : Arm64CiliumCallerHeaderTailValues.Storage m} {base original : BitVec 64}
    (stores : Arm64CiliumCallerStoreFrames.Stores (supplied := supplied) locals storage base original)
    (header : Arm64CiliumCallerHeaderSource.Header m)
    (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) (kind : BitVec 8) (nonzero : kind ≠ (0#8))
    (hentry : le.get Arm64Program._entry = some (.Vptr header.block 0))
    (tagged : le.get Arm64Program.___a64_memory_tag = some (.Vint (1#32)))
    (flagHeader : CC.Mem.load CC.Mptr supplied header.block 696 = some (.Vptr (storage.block 5) 0))
    (flagByte : CC.Mem.load .Mint8unsigned supplied (storage.block 5) 0 = some (.Vint (kind.setWidth 32))) :
    InternalRun ge 12 (.State reader Arm64MemcpyReadTag.afterTag k e le stores.tags.after)
      (.State reader selected (.Kseq result k) e (temps le (storage.block 5) kind) stores.tags.after) := by
  apply execute e le stores.tags.after k header.block (storage.block 5) kind nonzero hentry tagged
  · exact (Arm64CiliumCallerStoreFrames.header_frame stores header CC.Mptr 696).trans flagHeader
  · exact (Arm64CiliumCallerStoreFrames.bound_frame stores (storage.binding 5)
      (by decide +kernel : Arm64CiliumCallerStoreFrames.Unwritten
        (Arm64CiliumCallerHeaderTailValues.localName 5)) .Mint8unsigned 0).trans flagByte

end KProgFormal.ClightRefinement.Arm64CiliumCallerXDPReadRoute
