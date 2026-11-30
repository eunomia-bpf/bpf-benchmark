import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondWrite
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPReaders

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFrames
open Arm64CiliumCallerLink (allocation)
open Arm64CiliumCallerConfigByteSecondWrite (Stores)
open Arm64CiliumCallerHeaderSource (Header Sources declaration)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

abbrev Unwritten (id : CC.Ident) : Prop :=
  id ≠ Arm64CiliumCallerInitializers.name false 10 ∧ id ≠ Arm64CiliumCallerInitializers.name true 10
variable {m before : CC.Mem} {wordCells : Cells false m} {tagCells : Cells true m} {byte : BitVec 8}

theorem frontier (stores : Stores before wordCells tagCells byte) : stores.after.nextblock = before.nextblock :=
  Arm64CiliumCallerConfigByteSecondWrite.frontier stores
theorem access (stores : Stores before wordCells tagCells byte) : stores.after.access = before.access :=
  Arm64CiliumCallerConfigByteSecondWrite.access stores

theorem caller (stores : Stores before wordCells tagCells byte) : FrameBelow m.nextblock before stores.after := by
  have owned := (Arm64CiliumCallerMOVAllocation.storage m).1
  exact (FrameBelow.store (owned _ _ (wordCells.binding 10)).1 stores.word).trans
    (FrameBelow.store (owned _ _ (tagCells.binding 10)).1 stores.tag)

theorem bound_frame (stores : Stores before wordCells tagCells byte) {id : CC.Ident} {ty : CC.Ty} {b : CC.Block}
    (binding : (allocation m).1.get id = some (b,ty)) (outside : Unwritten id) (c : CC.Chunk) (o : Int) :
    CC.Mem.load c stores.after b o = CC.Mem.load c before b o :=
  Arm64CiliumCallerConfigByteSecondWrite.bound_frame stores binding outside.1 outside.2 c o

theorem checked_bound (stores : Stores before wordCells tagCells byte) {id : CC.Ident} {ty : CC.Ty} {b : CC.Block}
    (binding : (allocation m).1.get id = some (b,ty)) (outside : Unwritten id)
    (c : CC.Chunk) (o : CC.Integers.Ptrofs) :
    Arm64EntryMemory.load stores.after.nextblock c stores.after (.Vptr b o) =
      Arm64EntryMemory.load before.nextblock c before (.Vptr b o) := by
  simp only [Arm64EntryMemory.load,frontier stores]
  split
  · exact bound_frame stores binding outside c _
  · rfl

theorem header_frame (stores : Stores before wordCells tagCells byte) (entry : Header m) (c : CC.Chunk) (o : Int) :
    CC.Mem.load c stores.after entry.block o = CC.Mem.load c before entry.block o :=
  bound_frame stores entry.binding (by decide +kernel) c o

theorem header (stores : Stores before wordCells tagCells byte) (entry : Header m) (sources : Sources m)
    (prior : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12) :
    Arm64CiliumCallerHeaderSequence.Initialized entry sources stores.after 12 :=
  fun i below => (header_frame stores entry .Mint64 _).trans (prior i below)

theorem table_frame (stores : Stores before wordCells tagCells byte) (kind : Bool) (table : Table kind m)
    (c : CC.Chunk) (o : Int) : CC.Mem.load c stores.after table.block o = CC.Mem.load c before table.block o := by
  apply bound_frame stores table.binding
  cases kind <;> decide +kernel

theorem table_slots (stores : Stores before wordCells tagCells byte) (kind : Bool) (table : Table kind m)
    (cells : Cells kind m)
    (prior : ∀ i : Fin 31,CC.Mem.load .Mint64 before table.block (8*(i.val : Int)) = some (.Vptr (cells.block i) 0)) :
    ∀ i : Fin 31,CC.Mem.load .Mint64 stores.after table.block (8*(i.val : Int)) = some (.Vptr (cells.block i) 0) :=
  fun i => (table_frame stores kind table .Mint64 _).trans (prior i)

private theorem cell_names : ∀ kind (i : Fin 31),i ≠ 10 → Unwritten (Arm64CiliumCallerInitializers.name kind i) := by
  decide +kernel
private theorem source_names : ∀ i : Fin 12,Unwritten (declaration i).sourceName := by decide +kernel

/-- The other30 original two-table walks retain failure, undef and pointers. -/
theorem other_gpr (stores : Stores before wordCells tagCells byte)
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0)) (i : Fin 31) (different : i ≠ 10) :
    Arm64EntryMemory.gpr stores.after.nextblock stores.after (.Vptr entry.block 0) i.val =
      Arm64EntryMemory.gpr before.nextblock before (.Vptr entry.block 0) i.val := by
  rw [Arm64CiliumCallerLinkedLinkGPRFrame.form entry sources words tags wordCells tagCells
      (header stores entry sources headerReads)
      (table_slots stores false words wordCells wordSlots) (table_slots stores true tags tagCells tagSlots) i,
    Arm64CiliumCallerLinkedLinkGPRFrame.form entry sources words tags wordCells tagCells headerReads wordSlots tagSlots i,
    checked_bound stores (wordCells.binding i) (cell_names false i different) .Mint64 0,
    checked_bound stores (tagCells.binding i) (cell_names true i different) .Mint8unsigned 0]

/-- W10's actual scalar byte and tag0 are derived from these SAME stores. -/
theorem gpr10 (stores : Stores before wordCells tagCells byte)
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0)) :
    Arm64EntryMemory.gpr stores.after.nextblock stores.after (.Vptr entry.block 0) 10 =
      some (.Vlong (byte.setWidth 64),.Vint (0#32)) := by
  change Arm64EntryMemory.gpr stores.after.nextblock stores.after (.Vptr entry.block 0) (10 : Fin 31).val = _
  rw [Arm64CiliumCallerLinkedLinkGPRFrame.form entry sources words tags wordCells tagCells
      (header stores entry sources headerReads)
      (table_slots stores false words wordCells wordSlots) (table_slots stores true tags tagCells tagSlots) 10]
  have observations := Arm64CiliumCallerConfigByteSecondWrite.readback stores
  have word := Arm64ProducerEntryView.checked_load .Mint64 stores.after (wordCells.block 10) 0 _ observations.1
  have tag := Arm64ProducerEntryView.checked_load .Mint8unsigned stores.after (tagCells.block 10) 0 _ observations.2
  change Arm64EntryMemory.load stores.after.nextblock .Mint64 stores.after (.Vptr (wordCells.block 10) 0) = _ at word
  change Arm64EntryMemory.load stores.after.nextblock .Mint8unsigned stores.after (.Vptr (tagCells.block 10) 0) = _ at tag
  rw [word,tag]
  rfl

/-- Both actual embedded vector-pointer arrays are in the preserved header. -/
theorem pointers (stores : Stores before wordCells tagCells byte)
    (entry : Header m) (vectors : Arm64CiliumCallerVectorSource.Storage m)
    (prior : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors before 32) :
    Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors stores.after 32 :=
  fun high i below => (header_frame stores entry .Mint64 _).trans (prior high i below)

/-- Every vector half stays in the SAME actual allocated vector block. -/
theorem checked_vector (stores : Stores before wordCells tagCells byte)
    (vectors : Arm64CiliumCallerVectorSource.Storage m) (o : CC.Integers.Ptrofs) :
    Arm64EntryMemory.load stores.after.nextblock .Mint64 stores.after (.Vptr vectors.block o) =
      Arm64EntryMemory.load before.nextblock .Mint64 before (.Vptr vectors.block o) :=
  checked_bound stores vectors.binding (by decide +kernel) .Mint64 o

/-- All32 complete vector observations retain failures, undef and pointers. -/
theorem vectors (stores : Stores before wordCells tagCells byte)
    (entry : Header m) (storage : Arm64CiliumCallerVectorSource.Storage m)
    (prior : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry storage before 32) (i : Fin 32) :
    Arm64EntryMemory.vector stores.after.nextblock stores.after (.Vptr entry.block 0) i =
      Arm64EntryMemory.vector before.nextblock before (.Vptr entry.block 0) i := by
  rw [Arm64CiliumCallerLinkedLinkVectorFrame.form entry storage (pointers stores entry storage prior) i,
    Arm64CiliumCallerLinkedLinkVectorFrame.form entry storage prior i,
    checked_vector stores storage (Arm64CiliumCallerVectorPointerLoopValues.vectorPointerOffset false i),
    checked_vector stores storage (Arm64CiliumCallerVectorPointerLoopValues.vectorPointerOffset true i)]

/-- Preserve all twelve actual borrowed pointees. The GOT stores change
only the actual W10 word and tag cells, retaining actual SP/LR and flags. -/
theorem borrowed (stores : Stores before wordCells tagCells byte)
    (entry : Header m) (sources : Sources m)
    (prior : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (i : Fin 12) (c : CC.Chunk) :
    Arm64EntryMemory.borrowed stores.after.nextblock c stores.after
        (.Vptr entry.block 0) (declaration i).field =
      Arm64EntryMemory.borrowed before.nextblock c before (.Vptr entry.block 0) (declaration i).field := by
  rw [Arm64CiliumCallerLinkedLinkScalarFrame.borrowed_form entry sources
      (header stores entry sources prior) i c,
    Arm64CiliumCallerLinkedLinkScalarFrame.borrowed_form entry sources prior i c]
  exact checked_bound stores (sources.binding i) (source_names i) c 0

theorem sp (stores : Stores before wordCells tagCells byte)
    (entry : Header m) (sources : Sources m)
    (prior : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12) :
    Arm64EntryMemory.borrowed stores.after.nextblock .Mint64 stores.after (.Vptr entry.block 0)
      Arm64Program._sp =
    Arm64EntryMemory.borrowed before.nextblock .Mint64 before (.Vptr entry.block 0) Arm64Program._sp :=
  borrowed stores entry sources prior 5 .Mint64

/-- Preserve all four actual flag-byte readers, without imposing old zeros
or a successful final flag tuple as a premise. -/
theorem flags (stores : Stores before wordCells tagCells byte)
    (entry : Header m) (sources : Sources m)
    (prior : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12) :
    Arm64EntryMemory.flags stores.after.nextblock stores.after (.Vptr entry.block 0) =
      Arm64EntryMemory.flags before.nextblock before (.Vptr entry.block 0) := by
  have hn := borrowed stores entry sources prior 8 .Mint8unsigned
  have hz := borrowed stores entry sources prior 9 .Mint8unsigned
  have hc := borrowed stores entry sources prior 10 .Mint8unsigned
  have hv := borrowed stores entry sources prior 11 .Mint8unsigned
  change Arm64EntryMemory.borrowed stores.after.nextblock .Mint8unsigned stores.after
    (.Vptr entry.block 0) Arm64Program._n =
    Arm64EntryMemory.borrowed before.nextblock .Mint8unsigned before (.Vptr entry.block 0)
      Arm64Program._n at hn
  change Arm64EntryMemory.borrowed stores.after.nextblock .Mint8unsigned stores.after
    (.Vptr entry.block 0) Arm64Program._z =
    Arm64EntryMemory.borrowed before.nextblock .Mint8unsigned before (.Vptr entry.block 0)
      Arm64Program._z at hz
  change Arm64EntryMemory.borrowed stores.after.nextblock .Mint8unsigned stores.after
    (.Vptr entry.block 0) Arm64Program._c =
    Arm64EntryMemory.borrowed before.nextblock .Mint8unsigned before (.Vptr entry.block 0)
      Arm64Program._c at hc
  change Arm64EntryMemory.borrowed stores.after.nextblock .Mint8unsigned stores.after
    (.Vptr entry.block 0) Arm64Program._v =
    Arm64EntryMemory.borrowed before.nextblock .Mint8unsigned before (.Vptr entry.block 0)
      Arm64Program._v at hv
  simp only [Arm64EntryMemory.flags,hn,hz,hc,hv]


end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFrames
