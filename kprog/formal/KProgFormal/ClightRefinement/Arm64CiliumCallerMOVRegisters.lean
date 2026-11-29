import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVGPRFrame
import KProgFormal.ClightRefinement.Arm64CiliumCallerHeaderSource
import KProgFormal.ClightRefinement.Arm64CiliumCallerVectorPointerLoopValues

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVRegisters
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerMOVWrite (Resources Effect)
open Arm64CiliumCallerMOVContext (TableBinding)
open Arm64CiliumCallerMOVGPRFrame (Cells checked_bound)
open Arm64ProducerEntryView (flagIndex)
open Arm64CiliumCallerVectorPointerLoopValues (vectorPointerOffset)

/-- Current actual caller bindings and pointer slots, without flag/vector
data reads or an allocator borrowed from another export. -/
structure Extra (e : CC.Env) (m : CC.Mem) (entry sp vectors : CC.Block)
    (flagCells : Fin 4 → CC.Block) : Prop where
  spBinding : e.get ___a64_sp = some (sp,CC.tlong)
  flagBinding : ∀ i : Fin 4,
    e.get (Arm64CiliumCallerHeaderSource.declaration (flagIndex i)).sourceName =
      some (flagCells i,(Arm64CiliumCallerHeaderSource.declaration (flagIndex i)).sourceType)
  flagPointers : ∀ i : Fin 4,
    CC.Mem.load .Mint64 m entry (8*((flagIndex i).val : Int)) = some (.Vptr (flagCells i) 0)
  vectorBinding : e.get Arm64Entry.___a64_vectors = some (vectors,Arm64CiliumCallerVectorSource.vectorArrayType)
  vectorPointers : ∀ (high : Bool) (i : Fin 32),
    CC.Mem.load .Mint64 m entry ((if high then 352 else 96)+8*(i.val : Int)) =
      some (.Vptr vectors (vectorPointerOffset high i))

private theorem flag_names : ∀ i : Fin 4,
    (Arm64CiliumCallerHeaderSource.declaration (flagIndex i)).sourceName ≠ ___a64_x19 ∧
    (Arm64CiliumCallerHeaderSource.declaration (flagIndex i)).sourceName ≠ ___a64_x19_tag := by
  decide +kernel

private theorem borrowed_form (memory : CC.Mem) (entry block : CC.Block) (i : Fin 12) (chunk : CC.Chunk)
    (pointer : CC.Mem.load .Mint64 memory entry (8*(i.val : Int)) = some (.Vptr block 0)) :
    Arm64EntryMemory.borrowed memory.nextblock chunk memory (.Vptr entry 0) (Arm64Producer.headerField i) =
      Arm64EntryMemory.load memory.nextblock chunk memory (.Vptr block 0) := by
  simp only [Arm64EntryMemory.borrowed,
    Arm64ProducerEntryView.header_field_readback memory entry i _ pointer,bind,Option.bind_some]

variable {initial m after : CC.Mem} {e : CC.Env}
  {entry sp table word tags tagCell ctx vectors : CC.Block} {oldSP : CC.Val} {ofs : CC.Integers.Ptrofs}
  {flagCells : Fin 4 → CC.Block}

theorem sp_frame (resources : Resources e m entry sp table word tags tagCell oldSP)
    (extra : Extra e m entry sp vectors flagCells) (effect : Effect initial m after e word tagCell ctx ofs) :
    Arm64EntryMemory.borrowed after.nextblock .Mint64 after (.Vptr entry 0) Arm64Program._sp =
      Arm64EntryMemory.borrowed m.nextblock .Mint64 m (.Vptr entry 0) Arm64Program._sp := by
  have headerFrame := effect.other _ _ _ resources.header (by decide) (by decide)
  change Arm64EntryMemory.borrowed after.nextblock .Mint64 after (.Vptr entry 0) (Arm64Producer.headerField 5) =
    Arm64EntryMemory.borrowed m.nextblock .Mint64 m (.Vptr entry 0) (Arm64Producer.headerField 5)
  rw [borrowed_form after entry sp 5 .Mint64 ((headerFrame .Mint64 40).trans resources.spPointer),
    borrowed_form m entry sp 5 .Mint64 resources.spPointer]
  exact checked_bound effect _ _ _ extra.spBinding (by decide) (by decide) .Mint64 0

private theorem flag_borrowed (resources : Resources e m entry sp table word tags tagCell oldSP)
    (extra : Extra e m entry sp vectors flagCells) (effect : Effect initial m after e word tagCell ctx ofs)
    (i : Fin 4) :
    Arm64EntryMemory.borrowed after.nextblock .Mint8unsigned after (.Vptr entry 0)
        (Arm64Producer.headerField (flagIndex i)) =
      Arm64EntryMemory.borrowed m.nextblock .Mint8unsigned m (.Vptr entry 0)
        (Arm64Producer.headerField (flagIndex i)) := by
  have headerFrame := effect.other _ _ _ resources.header (by decide) (by decide)
  rw [borrowed_form after entry (flagCells i) (flagIndex i) .Mint8unsigned
      ((headerFrame .Mint64 _).trans (extra.flagPointers i)),
    borrowed_form m entry (flagCells i) (flagIndex i) .Mint8unsigned (extra.flagPointers i)]
  exact checked_bound effect _ _ _ (extra.flagBinding i) (flag_names i).1 (flag_names i).2 .Mint8unsigned 0

/-- The complete four-byte consumer observation is preserved, including
failed or undefined pointee loads; no successful flag reader is supplied. -/
theorem flags_frame (resources : Resources e m entry sp table word tags tagCell oldSP)
    (extra : Extra e m entry sp vectors flagCells) (effect : Effect initial m after e word tagCell ctx ofs) :
    Arm64EntryMemory.flags after.nextblock after (.Vptr entry 0) =
      Arm64EntryMemory.flags m.nextblock m (.Vptr entry 0) := by
  have n : Arm64EntryMemory.borrowed after.nextblock .Mint8unsigned after (.Vptr entry 0) Arm64Program._n =
      Arm64EntryMemory.borrowed m.nextblock .Mint8unsigned m (.Vptr entry 0) Arm64Program._n :=
    flag_borrowed resources extra effect 0
  have z : Arm64EntryMemory.borrowed after.nextblock .Mint8unsigned after (.Vptr entry 0) Arm64Program._z =
      Arm64EntryMemory.borrowed m.nextblock .Mint8unsigned m (.Vptr entry 0) Arm64Program._z :=
    flag_borrowed resources extra effect 1
  have c : Arm64EntryMemory.borrowed after.nextblock .Mint8unsigned after (.Vptr entry 0) Arm64Program._c =
      Arm64EntryMemory.borrowed m.nextblock .Mint8unsigned m (.Vptr entry 0) Arm64Program._c :=
    flag_borrowed resources extra effect 2
  have v : Arm64EntryMemory.borrowed after.nextblock .Mint8unsigned after (.Vptr entry 0) Arm64Program._v =
      Arm64EntryMemory.borrowed m.nextblock .Mint8unsigned m (.Vptr entry 0) Arm64Program._v :=
    flag_borrowed resources extra effect 3
  unfold Arm64EntryMemory.flags
  rw [n,z,c,v]

private theorem vector_form (memory : CC.Mem) (entry vectors : CC.Block)
    (pointers : ∀ (high : Bool) (i : Fin 32),
      CC.Mem.load .Mint64 memory entry ((if high then 352 else 96)+8*(i.val : Int)) =
        some (.Vptr vectors (vectorPointerOffset high i))) (i : Fin 32) :
    Arm64EntryMemory.vector memory.nextblock memory (.Vptr entry 0) i = (do
      let low ← Arm64EntryMemory.load memory.nextblock .Mint64 memory (.Vptr vectors (vectorPointerOffset false i))
      let high ← Arm64EntryMemory.load memory.nextblock .Mint64 memory (.Vptr vectors (vectorPointerOffset true i))
      pure (low,high)) := by
  have loArray : Arm64EntryMemory.fieldAddress (.Vptr entry 0) Arm64Program._vector_lo =
      some (.Vptr entry (CC.Integers.Ptrofs.repr 96)) := Arm64ProducerVectorView.array_address entry false
  have hiArray : Arm64EntryMemory.fieldAddress (.Vptr entry 0) Arm64Program._vector_hi =
      some (.Vptr entry (CC.Integers.Ptrofs.repr 352)) := Arm64ProducerVectorView.array_address entry true
  have loSlot := Arm64ProducerVectorView.slot_readback memory entry false i _ (pointers false i)
  have hiSlot := Arm64ProducerVectorView.slot_readback memory entry true i _ (pointers true i)
  simp only [Arm64EntryMemory.vector,loArray,hiArray,bind,pure,Option.bind_some]
  change ((Arm64EntryMemory.load memory.nextblock CC.Mptr memory
      (CC.Val.offsetPtr (.Vptr entry (CC.Integers.Ptrofs.repr 96)) (CC.Integers.Ptrofs.repr
        (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * (i.val : Int))))).bind fun low =>
    (Arm64EntryMemory.load memory.nextblock CC.Mptr memory
      (CC.Val.offsetPtr (.Vptr entry (CC.Integers.Ptrofs.repr 352)) (CC.Integers.Ptrofs.repr
        (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * (i.val : Int))))).bind fun high =>
    (Arm64EntryMemory.load memory.nextblock .Mint64 memory low).bind fun lowValue =>
    (Arm64EntryMemory.load memory.nextblock .Mint64 memory high).bind fun highValue =>
    some (lowValue,highValue)) = _
  change Arm64EntryMemory.load memory.nextblock CC.Mptr memory
    (CC.Val.offsetPtr (.Vptr entry (CC.Integers.Ptrofs.repr 96))
      (CC.Integers.Ptrofs.repr (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * (i.val : Int)))) =
    some (.Vptr vectors (vectorPointerOffset false i)) at loSlot
  change Arm64EntryMemory.load memory.nextblock CC.Mptr memory
    (CC.Val.offsetPtr (.Vptr entry (CC.Integers.Ptrofs.repr 352))
      (CC.Integers.Ptrofs.repr (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * (i.val : Int)))) =
    some (.Vptr vectors (vectorPointerOffset true i)) at hiSlot
  rw [loSlot,hiSlot]
  rfl

/-- Both complete vector halves are preserved through the actual anonymous
caller vector-array binding, without requiring successful data reads. -/
theorem vectors_frame (resources : Resources e m entry sp table word tags tagCell oldSP)
    (extra : Extra e m entry sp vectors flagCells) (effect : Effect initial m after e word tagCell ctx ofs)
    (i : Fin 32) :
    Arm64EntryMemory.vector after.nextblock after (.Vptr entry 0) i =
      Arm64EntryMemory.vector m.nextblock m (.Vptr entry 0) i := by
  have headerFrame := effect.other _ _ _ resources.header (by decide) (by decide)
  have pointers : ∀ (high : Bool) (i : Fin 32),
      CC.Mem.load .Mint64 after entry ((if high then 352 else 96)+8*(i.val : Int)) =
        some (.Vptr vectors (vectorPointerOffset high i)) :=
    fun high i => (headerFrame .Mint64 _).trans (extra.vectorPointers high i)
  rw [vector_form after entry vectors pointers i,vector_form m entry vectors extra.vectorPointers i,
    checked_bound effect _ _ _ extra.vectorBinding (by decide) (by decide) .Mint64 (vectorPointerOffset false i),
    checked_bound effect _ _ _ extra.vectorBinding (by decide) (by decide) .Mint64 (vectorPointerOffset true i)]

private theorem native_sp (s : Reference.AArch64.State) :
    Reference.AArch64.sp (Arm64CiliumCallerNativeContextMOV.after s) = Reference.AArch64.sp s :=
  (Arm64CiliumCallerNativeContextMOV.frame s).2.2.2.1 (.GPR 31) (by decide) (by decide)

private theorem native_vector (s : Reference.AArch64.State) (i : Fin 32) :
    Reference.AArch64.readVector (Arm64CiliumCallerNativeContextMOV.after s) i = Reference.AArch64.readVector s i :=
  (Arm64CiliumCallerNativeContextMOV.frame s).2.2.2.1 (.SFP (BitVec.ofNat 5 i.val))
    (by intro impossible;cases impossible) (by intro impossible;cases impossible)

private theorem native_flag (s : Reference.AArch64.State) (flag : PFlag) :
    read_flag flag (Arm64CiliumCallerNativeContextMOV.after s).machine = read_flag flag s.machine :=
  (Arm64CiliumCallerNativeContextMOV.frame s).2.2.2.1 (.FLAG flag)
    (by intro impossible;cases impossible) (by intro impossible;cases impossible)

/-- The full existing31GPR/SP/32vector/NZCV code-aware relation is derived
AFTER this same effect from its BEFORE relation and current actual resources. -/
theorem registers (resources : Resources e m entry sp table word tags tagCell oldSP)
    (tableBinding : TableBinding e table) (extra : Extra e m entry sp vectors flagCells)
    (effect : Effect initial m after e word tagCell ctx ofs)
    (blocks : Bool → Fin 31 → CC.Block) (cells : Cells e m table tags blocks)
    (r0Cell r0Tag : CC.Block) (reads : Arm64CiliumCallerMOVReaders.Reads m entry table r0Cell tags r0Tag ctx ofs)
    (labels : Arm64CodeRegisters.Labels) (addresses : Arm64Registers.PointerOrigins)
    (origins : Reference.Provenance.AArch64.Origins) (s : Reference.AArch64.State)
    (before : Arm64CodeRegisters.Represents labels addresses origins (fun r => r.val) m.nextblock m (.Vptr entry 0) s) :
    Arm64CodeRegisters.Represents labels addresses origins (fun r => r.val)
      after.nextblock after (.Vptr entry 0) (Arm64CiliumCallerNativeContextMOV.after s) := by
  refine ⟨Arm64CiliumCallerMOVGPRFrame.gprs resources tableBinding effect blocks cells reads labels addresses origins s before,
    ?_,?_,?_⟩
  · obtain ⟨offset,read,represented⟩ := before.sp
    exact ⟨offset,(sp_frame resources extra effect).trans read,(native_sp s).trans represented⟩
  · intro i
    rw [vectors_frame resources extra effect i,native_vector s i]
    exact before.vectors i
  · change Arm64EntryMemory.flags after.nextblock after (.Vptr entry 0) = _
    rw [flags_frame resources extra effect]
    simpa only [Arm64Nop.FlagsRepresent,native_flag] using before.flags

/-- Preserve SAME original166-step execution and both stores, now with the
whole derived register relation and real fetched native MOV checked step. -/
theorem paired {args : List CC.Val} {heap : CC.Mem} {entryTemps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e entryTemps heap) (access : m.access = heap.access)
    (resources : Resources e m entry sp table word tags tagCell oldSP) (tableBinding : TableBinding e table)
    (extra : Extra e m entry sp vectors flagCells) (blocks : Bool → Fin 31 → CC.Block) (cells : Cells e m table tags blocks)
    (r0Cell r0Tag : CC.Block) (reads : Arm64CiliumCallerMOVReaders.Reads m entry table r0Cell tags r0Tag ctx ofs)
    (labels : Arm64CodeRegisters.Labels) (addresses : Arm64Registers.PointerOrigins)
    (origins : Reference.Provenance.AArch64.Origins) (s : Reference.AArch64.State)
    (before : Arm64CodeRegisters.Represents labels addresses origins (fun r => r.val) m.nextblock m (.Vptr entry 0) s)
    (origin : BitVec 64) (pc : Reference.AArch64.pc s = origin+12#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine) (noError : read_err s.machine = .None)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ final, Effect initial m final e word tagCell ctx ofs ∧
      InternalRun ge 166 (.State procedure Arm64CiliumCallerMOVPrefix.loop k e le m)
        (.State procedure .Sskip k e (Arm64CiliumCallerMOVReaders.temps le ctx ofs) final) ∧
      Arm64CodeRegisters.Represents labels addresses origins (fun r => r.val)
        final.nextblock final (.Vptr entry 0) (Arm64CiliumCallerNativeContextMOV.after s) ∧
      Reference.AArch64.step s = ⟨Arm64CiliumCallerNativeContextMOV.after s,[],none⟩ := by
  have input := Arm64CiliumCallerMOVGPRFrame.incoming m entry table r0Cell tags r0Tag ctx ofs
    reads labels addresses origins s before
  obtain ⟨final,effect,run⟩ := Arm64CiliumCallerMOVWrite.execute entered access
    entry sp table word tags tagCell ctx r0Cell r0Tag oldSP ofs resources reads addresses (Reference.AArch64.gpr s 0) input le k
  exact ⟨final,effect,run,registers resources tableBinding extra effect blocks cells r0Cell r0Tag
    reads labels addresses origins s before,Arm64CiliumCallerNativeContextMOV.at_site origin s pc code noError⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVRegisters
