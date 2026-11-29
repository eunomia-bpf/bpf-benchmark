import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContext
import KProgFormal.ClightRefinement.Arm64CiliumCallerInitializers

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVGPRFrame
open Arm64CiliumCallerUnit
open Arm64CiliumCallerMOVWrite (Resources Effect)
open Arm64CiliumCallerMOVContext (TableBinding)

/-- Actual original cell names and current table slots, bound to THIS caller
environment. No old allocator or successful cell contents are supplied. -/
structure Cells (e : CC.Env) (m : CC.Mem) (table tags : CC.Block)
    (blocks : Bool → Fin 31 → CC.Block) : Prop where
  binding : ∀ (which : Bool) (i : Fin 31), e.get (Arm64CiliumCallerInitializers.name which i) =
    some (blocks which i,Arm64CiliumCallerTables.cellType which)
  slots : ∀ (which : Bool) (i : Fin 31), CC.Mem.load .Mint64 m (if which then tags else table) (8*(i.val : Int)) =
    some (.Vptr (blocks which i) 0)

private theorem names : ∀ which (i : Fin 31), i ≠ 19 →
    Arm64CiliumCallerInitializers.name which i ≠ ___a64_x19 ∧
    Arm64CiliumCallerInitializers.name which i ≠ ___a64_x19_tag := by decide +kernel

private theorem offsets : ∀ i : Fin 31,
    CC.Integers.Ptrofs.unsigned (CC.Integers.Ptrofs.repr (8*(i.val : Int))) = 8*(i.val : Int) := by
  decide +kernel

private theorem slot (memory : CC.Mem) (block : CC.Block) (i : Fin 31) (value : CC.Val)
    (read : CC.Mem.load .Mint64 memory block (8*(i.val : Int)) = some value) :
    Arm64EntryMemory.load memory.nextblock CC.Mptr memory
      (CC.Val.offsetPtr (.Vptr block 0) (CC.Integers.Ptrofs.repr
        (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * i.val))) = some value := by
  have address : CC.Val.offsetPtr (.Vptr block 0) (CC.Integers.Ptrofs.repr
      (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * i.val)) =
      .Vptr block (CC.Integers.Ptrofs.repr (8*(i.val : Int))) := by
    change CC.Val.Vptr block (CC.Integers.Ptrofs.add 0 (CC.Integers.Ptrofs.repr (8*(i.val : Int)))) = _
    exact congrArg (CC.Val.Vptr block) (BitVec.zero_add _)
  rw [address]
  apply Arm64ProducerEntryView.checked_load
  simpa only [CC.Mptr,CC.Archi.ptr64,ite_true,offsets i] using read

/-- Preserve the complete checked load, including failure and undefined or
pointer-valued data, using the SAME effect's actual local frame/frontier. -/
theorem checked_bound {initial m after : CC.Mem} {e : CC.Env} {word tagCell ctx : CC.Block}
    {ofs : CC.Integers.Ptrofs} (effect : Effect initial m after e word tagCell ctx ofs)
    (id : CC.Ident) (ty : CC.Ty) (block : CC.Block) (binding : e.get id = some (block,ty))
    (notWord : id ≠ ___a64_x19) (notTag : id ≠ ___a64_x19_tag)
    (chunk : CC.Chunk) (offset : CC.Integers.Ptrofs) :
    Arm64EntryMemory.load after.nextblock chunk after (.Vptr block offset) =
      Arm64EntryMemory.load m.nextblock chunk m (.Vptr block offset) := by
  simp only [Arm64EntryMemory.load,effect.frontier]
  split
  · exact effect.other id ty block binding notWord notTag chunk _
  · rfl

private theorem form (memory : CC.Mem) (entry table tags : CC.Block)
    (blocks : Bool → Fin 31 → CC.Block) (i : Fin 31)
    (wordRoot : CC.Mem.load .Mint64 memory entry 0 = some (.Vptr table 0))
    (tagRoot : CC.Mem.load .Mint64 memory entry 8 = some (.Vptr tags 0))
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 memory table (8*(i.val : Int)) = some (.Vptr (blocks false i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 memory tags (8*(i.val : Int)) = some (.Vptr (blocks true i) 0)) :
    Arm64EntryMemory.gpr memory.nextblock memory (.Vptr entry 0) i.val = (do
      let value ← Arm64EntryMemory.load memory.nextblock .Mint64 memory (.Vptr (blocks false i) 0)
      let kind ← Arm64EntryMemory.load memory.nextblock .Mint8unsigned memory (.Vptr (blocks true i) 0)
      pure (value,kind)) := by
  have wordField : Arm64EntryMemory.field memory.nextblock CC.Mptr memory (.Vptr entry 0)
      Arm64Program._cells = some (.Vptr table 0) :=
    Arm64ProducerEntryView.header_field_readback memory entry 0 _ wordRoot
  have tagField : Arm64EntryMemory.field memory.nextblock CC.Mptr memory (.Vptr entry 0)
      Arm64Program._tag_cells = some (.Vptr tags 0) :=
    Arm64ProducerEntryView.header_field_readback memory entry 1 _ tagRoot
  have wordSlot := slot memory table i _ (wordSlots i)
  have tagSlot := slot memory tags i _ (tagSlots i)
  simp only [Arm64EntryMemory.gpr,wordField,tagField,bind,pure,Option.bind_some]
  change ((Arm64EntryMemory.load memory.nextblock CC.Mptr memory
      (CC.Val.offsetPtr (.Vptr table 0) (CC.Integers.Ptrofs.repr
        (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * (i.val : Int))))).bind fun cell =>
    (Arm64EntryMemory.load memory.nextblock CC.Mptr memory
      (CC.Val.offsetPtr (.Vptr tags 0) (CC.Integers.Ptrofs.repr
        (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * (i.val : Int))))).bind fun tag =>
    (Arm64EntryMemory.load memory.nextblock .Mint64 memory cell).bind fun value =>
    (Arm64EntryMemory.load memory.nextblock .Mint8unsigned memory tag).bind fun kind =>
    some (value,kind)) = _
  rw [wordSlot,tagSlot]
  rfl

theorem other_gpr {initial m after : CC.Mem} {e : CC.Env}
    {entry sp table word tags tagCell ctx : CC.Block} {oldSP : CC.Val} {ofs : CC.Integers.Ptrofs}
    (resources : Resources e m entry sp table word tags tagCell oldSP)
    (tableBinding : TableBinding e table) (effect : Effect initial m after e word tagCell ctx ofs)
    (blocks : Bool → Fin 31 → CC.Block) (cells : Cells e m table tags blocks)
    (i : Fin 31) (different : i ≠ 19) :
    Arm64EntryMemory.gpr after.nextblock after (.Vptr entry 0) i.val =
      Arm64EntryMemory.gpr m.nextblock m (.Vptr entry 0) i.val := by
  have headerFrame := effect.other _ _ _ resources.header (by decide) (by decide)
  have tableFrame := effect.other _ _ _ tableBinding (by decide) (by decide)
  have tagsFrame := effect.other _ _ _ resources.tagTable (by decide) (by decide)
  have wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 after table (8*(i.val : Int)) = some (.Vptr (blocks false i) 0) :=
    fun i => (tableFrame .Mint64 _).trans (cells.slots false i)
  have tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 after tags (8*(i.val : Int)) = some (.Vptr (blocks true i) 0) :=
    fun i => (tagsFrame .Mint64 _).trans (cells.slots true i)
  rw [form after entry table tags blocks i ((headerFrame .Mint64 0).trans resources.wordRoot)
      ((headerFrame .Mint64 8).trans resources.tagRoot) wordSlots tagSlots,
    form m entry table tags blocks i resources.wordRoot resources.tagRoot (cells.slots false) (cells.slots true),
    checked_bound effect _ _ _ (cells.binding false i) (names false i different).1 (names false i different).2 .Mint64 0,
    checked_bound effect _ _ _ (cells.binding true i) (names true i different).1 (names true i different).2 .Mint8unsigned 0]

/-- The actual R0 observation and BEFORE register relation derive the
incoming current-X0 pointer binding; no extra ABI-result equality is needed. -/
theorem incoming (m : CC.Mem) (entry table r0Cell tags r0Tag ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (reads : Arm64CiliumCallerMOVReaders.Reads m entry table r0Cell tags r0Tag ctx ofs)
    (labels : Arm64CodeRegisters.Labels) (addresses : Arm64Registers.PointerOrigins)
    (origins : Reference.Provenance.AArch64.Origins) (s : Reference.AArch64.State)
    (before : Arm64CodeRegisters.Represents labels addresses origins (fun r => r.val) m.nextblock m (.Vptr entry 0) s) :
    Arm64Registers.ValueRep addresses (.Vptr ctx ofs) (Reference.AArch64.gpr s 0) := by
  obtain ⟨value,raw,tag,seen,represented,coordinate⟩ := before.gpr 0
  have observed := Arm64CiliumCallerMOVReaders.observation m entry table r0Cell tags r0Tag ctx ofs reads
  have same := Option.some.inj (seen.symm.trans observed)
  have valueEq : value = .Vptr ctx ofs := congrArg Prod.fst same
  have tagEq := CC.Val.Vint.inj (congrArg Prod.snd same)
  have exactTag : tag = 1 := by
    simpa using congrArg (fun bits : BitVec 32 => bits.setWidth 8) tagEq
  rw [valueEq] at represented
  rw [exactTag] at coordinate
  have current : Reference.AArch64.gpr s 0 = raw := by
    simpa [Arm64CodeRegisters.Coordinate,Reference.Provenance.AArch64.materialize] using coordinate
  rw [current]
  exact represented

private theorem native_names : ∀ i : Fin 31,i ≠ 19 →
    (StateField.GPR (BitVec.ofNat 5 i.val)) ≠ .GPR (19#5) := by decide +kernel

/-- All31 existing code-aware GPR clauses follow from the BEFORE relation,
actual current resources and SAME two-store effect. CODE9 keeps arbitrary
labels and transports through the unchanged actual native program. -/
theorem gprs {initial m after : CC.Mem} {e : CC.Env}
    {entry sp table word tags tagCell ctx r0Cell r0Tag : CC.Block} {oldSP : CC.Val} {ofs : CC.Integers.Ptrofs}
    (resources : Resources e m entry sp table word tags tagCell oldSP)
    (tableBinding : TableBinding e table) (effect : Effect initial m after e word tagCell ctx ofs)
    (blocks : Bool → Fin 31 → CC.Block) (cells : Cells e m table tags blocks)
    (reads : Arm64CiliumCallerMOVReaders.Reads m entry table r0Cell tags r0Tag ctx ofs)
    (labels : Arm64CodeRegisters.Labels) (addresses : Arm64Registers.PointerOrigins)
    (origins : Reference.Provenance.AArch64.Origins) (s : Reference.AArch64.State)
    (before : Arm64CodeRegisters.Represents labels addresses origins (fun r => r.val) m.nextblock m (.Vptr entry 0) s) :
    ∀ i : Reference.AArch64.Gpr, ∃ value raw tag,
      Arm64EntryMemory.gpr after.nextblock after (.Vptr entry 0) i.val = some (value,.Vint (tag.setWidth 32)) ∧
      Arm64Registers.ValueRep addresses value raw ∧
      Arm64CodeRegisters.Coordinate labels origins (Arm64CiliumCallerNativeContextMOV.after s) raw tag
        (Reference.AArch64.gpr (Arm64CiliumCallerNativeContextMOV.after s) i) := by
  intro i
  by_cases selected : i = 19
  · subst i
    exact Arm64CiliumCallerMOVContext.register resources tableBinding effect addresses origins labels s
      (incoming m entry table r0Cell tags r0Tag ctx ofs reads labels addresses origins s before)
  · obtain ⟨value,raw,tag,observed,represented,coordinate⟩ := before.gpr i
    refine ⟨value,raw,tag,(other_gpr resources tableBinding effect blocks cells i selected).trans observed,represented,?_⟩
    have unchanged : Reference.AArch64.gpr (Arm64CiliumCallerNativeContextMOV.after s) i = Reference.AArch64.gpr s i :=
      (Arm64CiliumCallerNativeContextMOV.frame s).2.2.2.1 _ (by intro impossible;cases impossible) (native_names i selected)
    have program : (Arm64CiliumCallerNativeContextMOV.after s).machine.program = s.machine.program := by
      rcases Arm64CiliumCallerNativeContextMOV.frame s with ⟨_,_,_,_,_,_,_,program,_,_,_⟩
      exact program
    rw [unchanged]
    exact Arm64CodeRegisters.coordinate_transport program coordinate

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVGPRFrame
