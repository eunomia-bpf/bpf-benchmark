import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteMemory

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteAddress
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

/-- Derive the actual X8 pointer/tag6 observation from original header and
separate borrowed word/tag tables on the current heap. -/
theorem read8 {m before : CC.Mem}
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0))
    (src : CC.Block)
    (pointer : CC.Mem.load .Mint64 before (wordCells.block 8) 0 = some (.Vptr src 0))
    (tag6 : CC.Mem.load .Mint8unsigned before (tagCells.block 8) 0 = some (.Vint (6#32))) :
    Arm64EntryMemory.gpr before.nextblock before (.Vptr entry.block 0) 8 =
      some (.Vptr src 0,.Vint (6#32)) := by
  change Arm64EntryMemory.gpr before.nextblock before (.Vptr entry.block 0) (8 : Fin 31).val = _
  rw [Arm64CiliumCallerLinkedLinkGPRFrame.form entry sources words tags wordCells tagCells headerReads wordSlots tagSlots 8]
  have word := Arm64ProducerEntryView.checked_load .Mint64 before (wordCells.block 8) 0 _ pointer
  have tag := Arm64ProducerEntryView.checked_load .Mint8unsigned before (tagCells.block 8) 0 _ tag6
  change Arm64EntryMemory.load before.nextblock .Mint64 before (.Vptr (wordCells.block 8) 0) = _ at word
  change Arm64EntryMemory.load before.nextblock .Mint8unsigned before (.Vptr (tagCells.block 8) 0) = _ at tag
  rw [word,tag]
  rfl

private theorem physical {labels addresses origins frontier memory entry src address}
    (s : Reference.AArch64.State)
    (h : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val) frontier memory entry s)
    (read8 : Arm64EntryMemory.gpr frontier memory entry 8 = some (.Vptr src 0,.Vint (6#32)))
    (binding : addresses src = some address) : Reference.AArch64.gpr s 8 = address := by
  obtain ⟨value,raw,tag,read,bits,coordinate⟩ := h.gpr 8
  have same : (CC.Val.Vptr src 0,CC.Val.Vint (6#32)) = (value,.Vint (tag.setWidth 32)) :=
    Option.some.inj (read8.symm.trans read)
  have valueEq : CC.Val.Vptr src 0 = value := congrArg Prod.fst same
  have tagEq := CC.Val.Vint.inj (congrArg Prod.snd same)
  subst value
  have narrow := congrArg (fun word : BitVec 32 => word.setWidth 8) tagEq
  have actualTag : tag = 6#8 := by
    simpa only [BitVec.setWidth_setWidth_of_le _ (by decide : 8 ≤ 32),BitVec.setWidth_eq,
      show (6#32).setWidth 8 = 6#8 from rfl] using narrow.symm
  have actualValue : Arm64Registers.ValueRep addresses (.Vptr src 0) address := by
    refine ⟨address,binding,?_⟩
    change address = address+0#64
    exact (BitVec.add_zero address).symm
  have actualRaw := Arm64Registers.valueRep_unique bits actualValue
  rw [actualTag,actualRaw] at coordinate
  simpa [Arm64CodeRegisters.Coordinate,Reference.Provenance.AArch64.materialize] using coordinate

/-- Current complete input relation plus original borrowed reads and the actual
source block origin derives the physical native X8 address. A source block is
never equated to the GOT page or a physical address. -/
theorem base {m before : CC.Mem} {labels addresses origins}
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0))
    (src : CC.Block) (address : BitVec 64)
    (pointer : CC.Mem.load .Mint64 before (wordCells.block 8) 0 = some (.Vptr src 0))
    (tag6 : CC.Mem.load .Mint8unsigned before (tagCells.block 8) 0 = some (.Vint (6#32)))
    (s : Reference.AArch64.State)
    (h : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val) before.nextblock before (.Vptr entry.block 0) s)
    (binding : addresses src = some address) : Reference.AArch64.gpr s 8 = address :=
  physical s h (read8 entry sources words tags wordCells tagCells headerReads wordSlots tagSlots src pointer tag6) binding

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteAddress
