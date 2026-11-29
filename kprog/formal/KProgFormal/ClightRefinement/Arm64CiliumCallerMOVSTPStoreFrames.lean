import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPBytes

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPStoreFrames
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (allocation)
open Arm64CiliumCallerHeaderTailValues (Storage)

/-- The four results returned by the actual original STP execution. -/
structure Stores {m before : CC.Mem} (storage : Storage m) (low high original : BitVec 64) where
  firstWord : Arm64CiliumCallerMOVSTPWriterWord20.Store (before := before) storage low
  firstTag : Arm64CiliumCallerMOVSTPWriterTag20.Store (before := firstWord.after) storage original
  secondWord : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := firstTag.after) storage high
  secondTag : Arm64CiliumCallerMOVSTPWriterTag19.Store (before := secondWord.after) storage
    (Arm64CiliumCallerMOVSTPWriterTag20.updated original)

abbrev Unwritten (id : CC.Ident) : Prop := id ≠ ___a64_stack ∧ id ≠ ___a64_stack_tag

variable {m before : CC.Mem} {storage : Storage m} {low high original : BitVec 64}

theorem frontier (stores : Stores (before := before) storage low high original) :
    stores.secondTag.after.nextblock = before.nextblock :=
  stores.secondTag.frontier.trans (stores.secondWord.frontier.trans
    (stores.firstTag.frontier.trans stores.firstWord.frontier))

theorem access (stores : Stores (before := before) storage low high original) :
    stores.secondTag.after.access = before.access :=
  Arm64CiliumCallerMOVSTPWordBytes.access stores.firstWord stores.firstTag stores.secondWord stores.secondTag

theorem caller (stores : Stores (before := before) storage low high original) :
    FrameBelow m.nextblock before stores.secondTag.after :=
  ((stores.firstWord.caller.trans stores.firstTag.caller).trans stores.secondWord.caller).trans
    stores.secondTag.caller

/-- Allocator injectivity frames actual bound locals through all four stores. -/
theorem bound_frame (stores : Stores (before := before) storage low high original)
    {id : CC.Ident} {ty : CC.Ty} {block : CC.Block}
    (binding : (allocation m).1.get id = some (block,ty)) (outside : Unwritten id)
    (chunk : CC.Chunk) (offset : Int) :
    CC.Mem.load chunk stores.secondTag.after block offset = CC.Mem.load chunk before block offset :=
  (Arm64CiliumCallerMOVSTPWriterTag19.bound_frame stores.secondTag binding outside.2 chunk offset).trans
    ((Arm64CiliumCallerMOVSTPWriterWord19.bound_frame stores.secondWord binding outside.1 chunk offset).trans
      ((Arm64CiliumCallerMOVSTPWriterTag20.bound_frame stores.firstTag binding outside.2 chunk offset).trans
        (Arm64CiliumCallerMOVSTPWriterWord20.bound_frame stores.firstWord binding outside.1 chunk offset)))

/-- The unchanged real frontier retains failed, undefined and pointer loads. -/
theorem checked_bound (stores : Stores (before := before) storage low high original)
    {id : CC.Ident} {ty : CC.Ty} {block : CC.Block}
    (binding : (allocation m).1.get id = some (block,ty)) (outside : Unwritten id)
    (chunk : CC.Chunk) (offset : CC.Integers.Ptrofs) :
    Arm64EntryMemory.load stores.secondTag.after.nextblock chunk stores.secondTag.after (.Vptr block offset) =
      Arm64EntryMemory.load before.nextblock chunk before (.Vptr block offset) := by
  simp only [Arm64EntryMemory.load,frontier stores]
  split
  · exact bound_frame stores binding outside chunk _
  · rfl

theorem header_frame (stores : Stores (before := before) storage low high original)
    (entry : Arm64CiliumCallerHeaderSource.Header m) (chunk : CC.Chunk) (offset : Int) :
    CC.Mem.load chunk stores.secondTag.after entry.block offset = CC.Mem.load chunk before entry.block offset :=
  bound_frame stores entry.binding (by decide +kernel) chunk offset

theorem header (stores : Stores (before := before) storage low high original)
    (entry : Arm64CiliumCallerHeaderSource.Header m) (sources : Arm64CiliumCallerHeaderSource.Sources m)
    (prior : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12) :
    Arm64CiliumCallerHeaderSequence.Initialized entry sources stores.secondTag.after 12 :=
  fun i below => (header_frame stores entry .Mint64 _).trans (prior i below)

theorem table_frame (stores : Stores (before := before) storage low high original)
    (kind : Bool) (table : Arm64CiliumCallerTables.Table kind m) (chunk : CC.Chunk) (offset : Int) :
    CC.Mem.load chunk stores.secondTag.after table.block offset = CC.Mem.load chunk before table.block offset := by
  apply bound_frame stores table.binding
  cases kind <;> decide +kernel

theorem table_slots (stores : Stores (before := before) storage low high original)
    (kind : Bool) (table : Arm64CiliumCallerTables.Table kind m)
    (cells : Arm64CiliumCallerInitializers.Cells kind m)
    (prior : ∀ i : Fin 31,CC.Mem.load .Mint64 before table.block (8*(i.val : Int)) =
      some (.Vptr (cells.block i) 0)) :
    ∀ i : Fin 31,CC.Mem.load .Mint64 stores.secondTag.after table.block (8*(i.val : Int)) =
      some (.Vptr (cells.block i) 0) :=
  fun i => (table_frame stores kind table .Mint64 _).trans (prior i)

theorem cell_names : ∀ kind (i : Fin 31),Unwritten (Arm64CiliumCallerInitializers.name kind i) := by
  decide +kernel

/-- These actual twelve header sources are all outside the two STP blocks. -/
theorem source_names : ∀ i : Fin 12,Unwritten (Arm64CiliumCallerHeaderSource.declaration i).sourceName := by
  decide +kernel

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPStoreFrames
