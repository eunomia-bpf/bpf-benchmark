import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPStoreFrames

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPReaders
open Arm64CiliumCallerMOVSTPStoreFrames
open Arm64CiliumCallerHeaderSource (Header Sources declaration)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

variable {m before : CC.Mem} {storage : Arm64CiliumCallerHeaderTailValues.Storage m}
  {low high original : BitVec 64}

/-- Preserve ALL31 actual two-table walks. Current header and table pointer
observations identify the real allocated cells; no after-reader result is assumed. -/
theorem gpr (stores : Stores (before := before) storage low high original)
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0)) (i : Fin 31) :
    Arm64EntryMemory.gpr stores.secondTag.after.nextblock stores.secondTag.after (.Vptr entry.block 0) i.val =
      Arm64EntryMemory.gpr before.nextblock before (.Vptr entry.block 0) i.val := by
  have finalHeader := Arm64CiliumCallerMOVSTPStoreFrames.header stores entry sources headerReads
  have finalWords := table_slots stores false words wordCells wordSlots
  have finalTags := table_slots stores true tags tagCells tagSlots
  rw [Arm64CiliumCallerLinkedLinkGPRFrame.form entry sources words tags wordCells tagCells
      finalHeader finalWords finalTags i,
    Arm64CiliumCallerLinkedLinkGPRFrame.form entry sources words tags wordCells tagCells
      headerReads wordSlots tagSlots i,
    checked_bound stores (wordCells.binding i) (cell_names false i) .Mint64 0,
    checked_bound stores (tagCells.binding i) (cell_names true i) .Mint8unsigned 0]

/-- Both actual embedded vector-pointer arrays are in the preserved header. -/
theorem pointers (stores : Stores (before := before) storage low high original)
    (entry : Header m) (vectors : Arm64CiliumCallerVectorSource.Storage m)
    (prior : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors before 32) :
    Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors stores.secondTag.after 32 :=
  fun high i below => (header_frame stores entry .Mint64 _).trans (prior high i below)

/-- Every vector half stays in the SAME actual allocated vector block. -/
theorem checked_vector (stores : Stores (before := before) storage low high original)
    (vectors : Arm64CiliumCallerVectorSource.Storage m) (o : CC.Integers.Ptrofs) :
    Arm64EntryMemory.load stores.secondTag.after.nextblock .Mint64 stores.secondTag.after (.Vptr vectors.block o) =
      Arm64EntryMemory.load before.nextblock .Mint64 before (.Vptr vectors.block o) :=
  checked_bound stores vectors.binding (by decide +kernel) .Mint64 o

/-- All32 complete vector observations retain failures, undef and pointers. -/
theorem vectors (stores : Stores (before := before) storage low high original)
    (entry : Header m) (storage : Arm64CiliumCallerVectorSource.Storage m)
    (prior : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry storage before 32) (i : Fin 32) :
    Arm64EntryMemory.vector stores.secondTag.after.nextblock stores.secondTag.after (.Vptr entry.block 0) i =
      Arm64EntryMemory.vector before.nextblock before (.Vptr entry.block 0) i := by
  rw [Arm64CiliumCallerLinkedLinkVectorFrame.form entry storage (pointers stores entry storage prior) i,
    Arm64CiliumCallerLinkedLinkVectorFrame.form entry storage prior i,
    checked_vector stores storage (Arm64CiliumCallerVectorPointerLoopValues.vectorPointerOffset false i),
    checked_vector stores storage (Arm64CiliumCallerVectorPointerLoopValues.vectorPointerOffset true i)]

/-- Preserve all twelve actual borrowed pointees. The STP stores change
only the stack and its tag block, retaining actual SP/LR and flags. -/
theorem borrowed (stores : Stores (before := before) storage low high original)
    (entry : Header m) (sources : Sources m)
    (prior : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (i : Fin 12) (c : CC.Chunk) :
    Arm64EntryMemory.borrowed stores.secondTag.after.nextblock c stores.secondTag.after
        (.Vptr entry.block 0) (declaration i).field =
      Arm64EntryMemory.borrowed before.nextblock c before (.Vptr entry.block 0) (declaration i).field := by
  rw [Arm64CiliumCallerLinkedLinkScalarFrame.borrowed_form entry sources
      (Arm64CiliumCallerMOVSTPStoreFrames.header stores entry sources prior) i c,
    Arm64CiliumCallerLinkedLinkScalarFrame.borrowed_form entry sources prior i c]
  exact checked_bound stores (sources.binding i) (source_names i) c 0

theorem sp (stores : Stores (before := before) storage low high original)
    (entry : Header m) (sources : Sources m)
    (prior : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12) :
    Arm64EntryMemory.borrowed stores.secondTag.after.nextblock .Mint64 stores.secondTag.after (.Vptr entry.block 0)
      Arm64Program._sp =
    Arm64EntryMemory.borrowed before.nextblock .Mint64 before (.Vptr entry.block 0) Arm64Program._sp :=
  borrowed stores entry sources prior 5 .Mint64

/-- Preserve all four actual flag-byte readers, without imposing old zeros
or a successful final flag tuple as a premise. -/
theorem flags (stores : Stores (before := before) storage low high original)
    (entry : Header m) (sources : Sources m)
    (prior : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12) :
    Arm64EntryMemory.flags stores.secondTag.after.nextblock stores.secondTag.after (.Vptr entry.block 0) =
      Arm64EntryMemory.flags before.nextblock before (.Vptr entry.block 0) := by
  have hn := borrowed stores entry sources prior 8 .Mint8unsigned
  have hz := borrowed stores entry sources prior 9 .Mint8unsigned
  have hc := borrowed stores entry sources prior 10 .Mint8unsigned
  have hv := borrowed stores entry sources prior 11 .Mint8unsigned
  change Arm64EntryMemory.borrowed stores.secondTag.after.nextblock .Mint8unsigned stores.secondTag.after
    (.Vptr entry.block 0) Arm64Program._n =
    Arm64EntryMemory.borrowed before.nextblock .Mint8unsigned before (.Vptr entry.block 0)
      Arm64Program._n at hn
  change Arm64EntryMemory.borrowed stores.secondTag.after.nextblock .Mint8unsigned stores.secondTag.after
    (.Vptr entry.block 0) Arm64Program._z =
    Arm64EntryMemory.borrowed before.nextblock .Mint8unsigned before (.Vptr entry.block 0)
      Arm64Program._z at hz
  change Arm64EntryMemory.borrowed stores.secondTag.after.nextblock .Mint8unsigned stores.secondTag.after
    (.Vptr entry.block 0) Arm64Program._c =
    Arm64EntryMemory.borrowed before.nextblock .Mint8unsigned before (.Vptr entry.block 0)
      Arm64Program._c at hc
  change Arm64EntryMemory.borrowed stores.secondTag.after.nextblock .Mint8unsigned stores.secondTag.after
    (.Vptr entry.block 0) Arm64Program._v =
    Arm64EntryMemory.borrowed before.nextblock .Mint8unsigned before (.Vptr entry.block 0)
      Arm64Program._v at hv
  simp only [Arm64EntryMemory.flags,hn,hz,hc,hv]

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPReaders
