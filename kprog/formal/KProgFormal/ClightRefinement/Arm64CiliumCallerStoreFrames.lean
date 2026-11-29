import KProgFormal.ClightRefinement.Arm64CiliumCallerStackBytes
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkGPRFrame
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkVectorFrame

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerStoreFrames
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (allocation)

/-- Package the SAME existing cache and three writer results. No operation is
executed and no replacement result or heap is selected. -/
structure Stores {m supplied : CC.Mem} (locals : Arm64CiliumCallerDefaults.Locals m)
    (storage : Arm64CiliumCallerHeaderTailValues.Storage m) (base original : BitVec 64) where
  cache : Arm64CiliumCallerReturnMemory.Store (supplied := supplied) locals base
  word : Arm64CiliumCallerMemoryWriterWord.Store (before := cache.after) storage base
  payload : Arm64CiliumCallerMemoryWriterPayload.Store (before := word.after) storage
  tags : Arm64CiliumCallerMemoryWriterTag.Store (before := payload.after) storage original

/-- Only these five actual allocated locals are written by this prefix. -/
abbrev Unwritten (id : CC.Ident) : Prop :=
  id ≠ Arm64CiliumCallerDefaults.name 3 ∧ id ≠ Arm64CiliumCallerDefaults.name 5 ∧
  id ≠ ___a64_stack ∧ id ≠ ___a64_stack_payload ∧ id ≠ ___a64_stack_tag

variable {m supplied : CC.Mem} {locals : Arm64CiliumCallerDefaults.Locals m}
  {storage : Arm64CiliumCallerHeaderTailValues.Storage m} {base original : BitVec 64}

theorem frontier (stores : Stores (supplied := supplied) locals storage base original) :
    stores.tags.after.nextblock = supplied.nextblock :=
  stores.tags.frontier.trans (stores.payload.frontier.trans
    (stores.word.frontier.trans stores.cache.frontier))

theorem access (stores : Stores (supplied := supplied) locals storage base original) :
    stores.tags.after.access = supplied.access :=
  stores.tags.access.trans (stores.payload.access.trans
    (stores.word.access.trans stores.cache.access))

/-- These SAME five writes preserve raw contents and both permission maps
in every old caller block, starting at CURRENT supplied memory. -/
theorem caller (stores : Stores (supplied := supplied) locals storage base original) :
    FrameBelow m.nextblock supplied stores.tags.after :=
  ((stores.cache.caller.trans stores.word.caller).trans stores.payload.caller).trans stores.tags.caller

/-- Actual allocator injectivity, not a supplied nonaliasing oracle, frames
any other bound local through all five concrete writes. -/
theorem bound_frame (stores : Stores (supplied := supplied) locals storage base original)
    {id : CC.Ident} {ty : CC.Ty} {block : CC.Block}
    (binding : (allocation m).1.get id = some (block,ty)) (outside : Unwritten id)
    (c : CC.Chunk) (o : Int) :
    CC.Mem.load c stores.tags.after block o = CC.Mem.load c supplied block o := by
  obtain ⟨notReturn,notValid,notWord,notPayload,notTag⟩ := outside
  exact (Arm64CiliumCallerMemoryWriterTag.bound_frame stores.tags binding notTag c o).trans
    ((Arm64CiliumCallerMemoryWriterPayload.bound_frame stores.payload binding notPayload c o).trans
      ((Arm64CiliumCallerMemoryWriterWord.bound_frame stores.word binding notWord c o).trans
        (Arm64CiliumCallerReturnMemory.bound_frame stores.cache binding notReturn notValid c o)))

/-- Checked reads retain the actual current frontier and preserve failure,
undef and pointer values, as well as successful scalar loads. -/
theorem checked_bound (stores : Stores (supplied := supplied) locals storage base original)
    {id : CC.Ident} {ty : CC.Ty} {block : CC.Block}
    (binding : (allocation m).1.get id = some (block,ty)) (outside : Unwritten id)
    (c : CC.Chunk) (o : CC.Integers.Ptrofs) :
    Arm64EntryMemory.load stores.tags.after.nextblock c stores.tags.after (.Vptr block o) =
      Arm64EntryMemory.load supplied.nextblock c supplied (.Vptr block o) := by
  simp only [Arm64EntryMemory.load,frontier stores]
  split
  · exact bound_frame stores binding outside c _
  · rfl

theorem header_frame (stores : Stores (supplied := supplied) locals storage base original)
    (header : Arm64CiliumCallerHeaderSource.Header m) (c : CC.Chunk) (o : Int) :
    CC.Mem.load c stores.tags.after header.block o = CC.Mem.load c supplied header.block o :=
  bound_frame stores header.binding (by decide +kernel) c o

theorem header (stores : Stores (supplied := supplied) locals storage base original)
    (entry : Arm64CiliumCallerHeaderSource.Header m) (sources : Arm64CiliumCallerHeaderSource.Sources m)
    (prior : Arm64CiliumCallerHeaderSequence.Initialized entry sources supplied 12) :
    Arm64CiliumCallerHeaderSequence.Initialized entry sources stores.tags.after 12 :=
  fun i below => (header_frame stores entry .Mint64 _).trans (prior i below)

theorem table_frame (stores : Stores (supplied := supplied) locals storage base original)
    (which : Bool) (table : Arm64CiliumCallerTables.Table which m) (c : CC.Chunk) (o : Int) :
    CC.Mem.load c stores.tags.after table.block o = CC.Mem.load c supplied table.block o := by
  apply bound_frame stores table.binding
  cases which <;> decide +kernel

theorem table_slots (stores : Stores (supplied := supplied) locals storage base original)
    (which : Bool) (table : Arm64CiliumCallerTables.Table which m)
    (cells : Arm64CiliumCallerInitializers.Cells which m)
    (prior : ∀ i : Fin 31,CC.Mem.load .Mint64 supplied table.block (8*(i.val : Int)) =
      some (.Vptr (cells.block i) 0)) :
    ∀ i : Fin 31,CC.Mem.load .Mint64 stores.tags.after table.block (8*(i.val : Int)) =
      some (.Vptr (cells.block i) 0) :=
  fun i => (table_frame stores which table .Mint64 _).trans (prior i)

theorem cell_names : ∀ which (i : Fin 31),Unwritten (Arm64CiliumCallerInitializers.name which i) := by
  decide +kernel

theorem source_names : ∀ i : Fin 12,i ≠ 3 → i ≠ 7 →
    Unwritten (Arm64CiliumCallerHeaderSource.declaration i).sourceName := by
  decide +kernel

end KProgFormal.ClightRefinement.Arm64CiliumCallerStoreFrames
