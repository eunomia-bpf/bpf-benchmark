import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondCopy
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPReaders

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondCopyFrames
open Arm64CiliumCallerLink (allocation)
open Arm64CiliumCallerConfigByteCopy (Stores)
open Arm64CiliumCallerHeaderSource (Header Sources declaration)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

abbrev Unwritten (id : CC.Ident) : Prop := id ≠ Arm64CiliumCallerUnit.___kprog_c_load_value__51
variable {m before : CC.Mem} {wordCells : Cells false m} {tagCells : Cells true m} {src dst : CC.Block}

theorem frontier (effect : Stores before src dst) : effect.after.nextblock = before.nextblock :=
  Arm64CiliumCallerConfigByteCopy.frontier effect
theorem access (effect : Stores before src dst) : effect.after.access = before.access :=
  Arm64CiliumCallerConfigByteCopy.access effect

theorem caller (effect : Stores before src dst)
    (destination : (allocation m).1.get Arm64CiliumCallerUnit.___kprog_c_load_value__51 = some (dst,CC.tuchar)) :
    FrameBelow m.nextblock before effect.after :=
  Arm64CiliumCallerConfigByteCopy.caller effect m.nextblock
    ((Arm64CiliumCallerMOVAllocation.storage m).1 _ _ destination).1

theorem bound_frame (stores : Stores before src dst)
    (destination : (allocation m).1.get Arm64CiliumCallerUnit.___kprog_c_load_value__51 = some (dst,CC.tuchar))
    {id : CC.Ident} {ty : CC.Ty} {b : CC.Block}
    (binding : (allocation m).1.get id = some (b,ty)) (outside : Unwritten id) (c : CC.Chunk) (o : Int) :
    CC.Mem.load c stores.after b o = CC.Mem.load c before b o := by
  have other := (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _ binding destination outside
  exact Arm64CiliumCallerConfigByteCopy.load_frame stores c b o (.inl other)

theorem checked_bound (stores : Stores before src dst)
    (destination : (allocation m).1.get Arm64CiliumCallerUnit.___kprog_c_load_value__51 = some (dst,CC.tuchar)) {id : CC.Ident} {ty : CC.Ty} {b : CC.Block}
    (binding : (allocation m).1.get id = some (b,ty)) (outside : Unwritten id)
    (c : CC.Chunk) (o : CC.Integers.Ptrofs) :
    Arm64EntryMemory.load stores.after.nextblock c stores.after (.Vptr b o) =
      Arm64EntryMemory.load before.nextblock c before (.Vptr b o) := by
  simp only [Arm64EntryMemory.load,frontier stores]
  split
  · exact bound_frame stores destination binding outside c _
  · rfl

theorem header_frame (stores : Stores before src dst)
    (destination : (allocation m).1.get Arm64CiliumCallerUnit.___kprog_c_load_value__51 = some (dst,CC.tuchar)) (entry : Header m) (c : CC.Chunk) (o : Int) :
    CC.Mem.load c stores.after entry.block o = CC.Mem.load c before entry.block o :=
  bound_frame stores destination entry.binding (by decide +kernel) c o

theorem header (stores : Stores before src dst)
    (destination : (allocation m).1.get Arm64CiliumCallerUnit.___kprog_c_load_value__51 = some (dst,CC.tuchar)) (entry : Header m) (sources : Sources m)
    (prior : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12) :
    Arm64CiliumCallerHeaderSequence.Initialized entry sources stores.after 12 :=
  fun i below => (header_frame stores destination entry .Mint64 _).trans (prior i below)

theorem table_frame (stores : Stores before src dst)
    (destination : (allocation m).1.get Arm64CiliumCallerUnit.___kprog_c_load_value__51 = some (dst,CC.tuchar)) (kind : Bool) (table : Table kind m)
    (c : CC.Chunk) (o : Int) : CC.Mem.load c stores.after table.block o = CC.Mem.load c before table.block o := by
  apply bound_frame stores destination table.binding
  cases kind <;> decide +kernel

theorem table_slots (stores : Stores before src dst)
    (destination : (allocation m).1.get Arm64CiliumCallerUnit.___kprog_c_load_value__51 = some (dst,CC.tuchar)) (kind : Bool) (table : Table kind m)
    (cells : Cells kind m)
    (prior : ∀ i : Fin 31,CC.Mem.load .Mint64 before table.block (8*(i.val : Int)) = some (.Vptr (cells.block i) 0)) :
    ∀ i : Fin 31,CC.Mem.load .Mint64 stores.after table.block (8*(i.val : Int)) = some (.Vptr (cells.block i) 0) :=
  fun i => (table_frame stores destination kind table .Mint64 _).trans (prior i)

private theorem cell_names : ∀ kind (i : Fin 31),Unwritten (Arm64CiliumCallerInitializers.name kind i) := by
  decide +kernel
private theorem source_names : ∀ i : Fin 12,Unwritten (declaration i).sourceName := by decide +kernel

/-- All31 original two-table walks retain failure, undef and pointers. -/
theorem gpr (stores : Stores before src dst)
    (destination : (allocation m).1.get Arm64CiliumCallerUnit.___kprog_c_load_value__51 = some (dst,CC.tuchar))
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0)) (i : Fin 31) :
    Arm64EntryMemory.gpr stores.after.nextblock stores.after (.Vptr entry.block 0) i.val =
      Arm64EntryMemory.gpr before.nextblock before (.Vptr entry.block 0) i.val := by
  rw [Arm64CiliumCallerLinkedLinkGPRFrame.form entry sources words tags wordCells tagCells
      (header stores destination entry sources headerReads)
      (table_slots stores destination false words wordCells wordSlots) (table_slots stores destination true tags tagCells tagSlots) i,
    Arm64CiliumCallerLinkedLinkGPRFrame.form entry sources words tags wordCells tagCells headerReads wordSlots tagSlots i,
    checked_bound stores destination (wordCells.binding i) (cell_names false i) .Mint64 0,
    checked_bound stores destination (tagCells.binding i) (cell_names true i) .Mint8unsigned 0]

/-- Both actual embedded vector-pointer arrays are in the preserved header. -/
theorem pointers (stores : Stores before src dst)
    (destination : (allocation m).1.get Arm64CiliumCallerUnit.___kprog_c_load_value__51 = some (dst,CC.tuchar))
    (entry : Header m) (vectors : Arm64CiliumCallerVectorSource.Storage m)
    (prior : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors before 32) :
    Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors stores.after 32 :=
  fun high i below => (header_frame stores destination entry .Mint64 _).trans (prior high i below)

/-- Every vector half stays in the SAME actual allocated vector block. -/
theorem checked_vector (stores : Stores before src dst)
    (destination : (allocation m).1.get Arm64CiliumCallerUnit.___kprog_c_load_value__51 = some (dst,CC.tuchar))
    (vectors : Arm64CiliumCallerVectorSource.Storage m) (o : CC.Integers.Ptrofs) :
    Arm64EntryMemory.load stores.after.nextblock .Mint64 stores.after (.Vptr vectors.block o) =
      Arm64EntryMemory.load before.nextblock .Mint64 before (.Vptr vectors.block o) :=
  checked_bound stores destination vectors.binding (by decide +kernel) .Mint64 o

/-- All32 complete vector observations retain failures, undef and pointers. -/
theorem vectors (stores : Stores before src dst)
    (destination : (allocation m).1.get Arm64CiliumCallerUnit.___kprog_c_load_value__51 = some (dst,CC.tuchar))
    (entry : Header m) (storage : Arm64CiliumCallerVectorSource.Storage m)
    (prior : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry storage before 32) (i : Fin 32) :
    Arm64EntryMemory.vector stores.after.nextblock stores.after (.Vptr entry.block 0) i =
      Arm64EntryMemory.vector before.nextblock before (.Vptr entry.block 0) i := by
  rw [Arm64CiliumCallerLinkedLinkVectorFrame.form entry storage (pointers stores destination entry storage prior) i,
    Arm64CiliumCallerLinkedLinkVectorFrame.form entry storage prior i,
    checked_vector stores destination storage (Arm64CiliumCallerVectorPointerLoopValues.vectorPointerOffset false i),
    checked_vector stores destination storage (Arm64CiliumCallerVectorPointerLoopValues.vectorPointerOffset true i)]

/-- Preserve all twelve actual borrowed pointees. The one-byte local copy changes
only its original local destination, retaining actual SP/LR and flags. -/
theorem borrowed (stores : Stores before src dst)
    (destination : (allocation m).1.get Arm64CiliumCallerUnit.___kprog_c_load_value__51 = some (dst,CC.tuchar))
    (entry : Header m) (sources : Sources m)
    (prior : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (i : Fin 12) (c : CC.Chunk) :
    Arm64EntryMemory.borrowed stores.after.nextblock c stores.after
        (.Vptr entry.block 0) (declaration i).field =
      Arm64EntryMemory.borrowed before.nextblock c before (.Vptr entry.block 0) (declaration i).field := by
  rw [Arm64CiliumCallerLinkedLinkScalarFrame.borrowed_form entry sources
      (header stores destination entry sources prior) i c,
    Arm64CiliumCallerLinkedLinkScalarFrame.borrowed_form entry sources prior i c]
  exact checked_bound stores destination (sources.binding i) (source_names i) c 0

theorem sp (stores : Stores before src dst)
    (destination : (allocation m).1.get Arm64CiliumCallerUnit.___kprog_c_load_value__51 = some (dst,CC.tuchar))
    (entry : Header m) (sources : Sources m)
    (prior : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12) :
    Arm64EntryMemory.borrowed stores.after.nextblock .Mint64 stores.after (.Vptr entry.block 0)
      Arm64Program._sp =
    Arm64EntryMemory.borrowed before.nextblock .Mint64 before (.Vptr entry.block 0) Arm64Program._sp :=
  borrowed stores destination entry sources prior 5 .Mint64

/-- Preserve all four actual flag-byte readers, without imposing old zeros
or a successful final flag tuple as a premise. -/
theorem flags (stores : Stores before src dst)
    (destination : (allocation m).1.get Arm64CiliumCallerUnit.___kprog_c_load_value__51 = some (dst,CC.tuchar))
    (entry : Header m) (sources : Sources m)
    (prior : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12) :
    Arm64EntryMemory.flags stores.after.nextblock stores.after (.Vptr entry.block 0) =
      Arm64EntryMemory.flags before.nextblock before (.Vptr entry.block 0) := by
  have hn := borrowed stores destination entry sources prior 8 .Mint8unsigned
  have hz := borrowed stores destination entry sources prior 9 .Mint8unsigned
  have hc := borrowed stores destination entry sources prior 10 .Mint8unsigned
  have hv := borrowed stores destination entry sources prior 11 .Mint8unsigned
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


/-- A copy into the actual original second local byte51 preserves the complete current
register relation, including CODE9 and all raw header/table observations. -/
theorem represents {labels addresses origins} (stores : Stores before src dst)
    (destination : (allocation m).1.get Arm64CiliumCallerUnit.___kprog_c_load_value__51 = some (dst,CC.tuchar))
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0))
    (storage : Arm64CiliumCallerVectorSource.Storage m)
    (vectorPointers : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry storage before 32)
    (s : Reference.AArch64.State)
    (h : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      before.nextblock before (.Vptr entry.block 0) s) :
    Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      stores.after.nextblock stores.after (.Vptr entry.block 0) s := by
  refine ⟨?_,?_,?_,?_⟩
  · intro i
    obtain ⟨value,raw,tag,read,bits,coordinate⟩ := h.gpr i
    refine ⟨value,raw,tag,?_,bits,coordinate⟩
    rw [gpr stores destination entry sources words tags headerReads wordSlots tagSlots i]
    exact read
  · obtain ⟨offset,read,coordinate⟩ := h.sp
    refine ⟨offset,?_,coordinate⟩
    rw [sp stores destination entry sources headerReads]
    exact read
  · intro i
    rw [vectors stores destination entry storage vectorPointers i]
    exact h.vectors i
  · have current := h.flags
    unfold Arm64Nop.FlagsRepresent at current ⊢
    rw [flags stores destination entry sources headerReads]
    exact current

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondCopyFrames
