import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkFrame

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkGPRFrame
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerLinkedLinkView (Result)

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

/-- The original successful header/table pointer reads expose ONLY the two
actual checked cell loads. The cell contents may be undef, pointers or fail. -/
theorem form {m memory : CC.Mem} (header : Header m) (sources : Sources m)
    (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized header sources memory 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 memory words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 memory tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0)) (i : Fin 31) :
    Arm64EntryMemory.gpr memory.nextblock memory (.Vptr header.block 0) i.val = (do
      let value ← Arm64EntryMemory.load memory.nextblock .Mint64 memory (.Vptr (wordCells.block i) 0)
      let kind ← Arm64EntryMemory.load memory.nextblock .Mint8unsigned memory (.Vptr (tagCells.block i) 0)
      pure (value,kind)) := by
  have wordHeader := headerReads 0 (by decide)
  have tagHeader := headerReads 1 (by decide)
  have wordBlock : sources.block 0 = words.block := Arm64CiliumCallerGPRView.table_blocks sources false words
  have tagBlock : sources.block 1 = tags.block := Arm64CiliumCallerGPRView.table_blocks sources true tags
  rw [wordBlock] at wordHeader
  rw [tagBlock] at tagHeader
  change CC.Mem.load .Mint64 memory header.block 0 = some (.Vptr words.block 0) at wordHeader
  change CC.Mem.load .Mint64 memory header.block 8 = some (.Vptr tags.block 0) at tagHeader
  have wordField : Arm64EntryMemory.field memory.nextblock CC.Mptr memory (.Vptr header.block 0)
      Arm64Program._cells = some (.Vptr words.block 0) := by
    apply Arm64ProducerEntryView.header_field_readback memory header.block 0
    exact wordHeader
  have tagField : Arm64EntryMemory.field memory.nextblock CC.Mptr memory (.Vptr header.block 0)
      Arm64Program._tag_cells = some (.Vptr tags.block 0) := by
    apply Arm64ProducerEntryView.header_field_readback memory header.block 1
    exact tagHeader
  have wordSlot := slot memory words.block i _ (wordSlots i)
  have tagSlot := slot memory tags.block i _ (tagSlots i)
  simp only [Arm64EntryMemory.gpr,wordField,tagField,bind,pure,Option.bind_some]
  change ((Arm64EntryMemory.load memory.nextblock CC.Mptr memory
      (CC.Val.offsetPtr (.Vptr words.block 0) (CC.Integers.Ptrofs.repr
        (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * (i.val : Int))))).bind fun cell =>
    (Arm64EntryMemory.load memory.nextblock CC.Mptr memory
      (CC.Val.offsetPtr (.Vptr tags.block 0) (CC.Integers.Ptrofs.repr
        (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * (i.val : Int))))).bind fun tag =>
    (Arm64EntryMemory.load memory.nextblock .Mint64 memory cell).bind fun value =>
    (Arm64EntryMemory.load memory.nextblock .Mint8unsigned memory tag).bind fun kind =>
    some (value,kind)) = _
  rw [wordSlot,tagSlot]
  rfl

/-- Preserve checked observations as well as actual imported cell loads,
using the result's unchanged frontier. No successful cell read is required. -/
theorem checked_cell {m before after : CC.Mem} {header : Header m} {sources : Sources m}
    {words : Table false m} {tags : Table true m}
    {word : Arm64CiliumCallerTables.Cell false m} {tag : Arm64CiliumCallerTables.Cell true m}
    {le : CC.TempEnv} {k : CC.Cont}
    (result : Result header sources words tags word tag le k before after)
    (which : Bool) (cells : Cells which m) (i : Fin 31) (different : i ≠ 30) (c : CC.Chunk) :
    Arm64EntryMemory.load after.nextblock c after (.Vptr (cells.block i) 0) =
      Arm64EntryMemory.load before.nextblock c before (.Vptr (cells.block i) 0) := by
  simp only [Arm64EntryMemory.load,result.frontier]
  split
  · exact Arm64CiliumCallerLinkedLinkFrame.cell_frame result which cells i different c 0
  · rfl

/-- Every original GPR consumer except R30 is identical after the SAME
full LINK51 result, including failure, undef and pointer-valued cells.
Only actual current initialized slots are supplied, not a final relation. -/
theorem other_gpr {m before after : CC.Mem} {header : Header m} {sources : Sources m}
    {words : Table false m} {tags : Table true m}
    {word : Arm64CiliumCallerTables.Cell false m} {tag : Arm64CiliumCallerTables.Cell true m}
    {le : CC.TempEnv} {k : CC.Cont}
    (result : Result header sources words tags word tag le k before after)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0)) (i : Fin 31) (different : i ≠ 30) :
    Arm64EntryMemory.gpr after.nextblock after (.Vptr header.block 0) i.val =
      Arm64EntryMemory.gpr before.nextblock before (.Vptr header.block 0) i.val := by
  have beforeHeader : Arm64CiliumCallerHeaderSequence.Initialized header sources before 12 :=
    fun j below => (result.headerFrame .Mint64 (8*(j.val : Int))).symm.trans (result.headerReads j below)
  have wordFinal := Arm64CiliumCallerLinkedLinkFrame.table_slots result false words wordCells wordSlots
  have tagFinal := Arm64CiliumCallerLinkedLinkFrame.table_slots result true tags tagCells tagSlots
  rw [form header sources words tags wordCells tagCells result.headerReads wordFinal tagFinal i,
    form header sources words tags wordCells tagCells beforeHeader wordSlots tagSlots i,
    checked_cell result false wordCells i different .Mint64,
    checked_cell result true tagCells i different .Mint8unsigned]

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkGPRFrame
