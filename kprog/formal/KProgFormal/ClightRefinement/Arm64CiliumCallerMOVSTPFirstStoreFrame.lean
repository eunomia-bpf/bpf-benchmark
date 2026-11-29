import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterSuffix20
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPPostindex

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPFirstStoreFrame
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (allocation)
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

private theorem table_names : ∀ tags,
    Arm64CiliumCallerTables.tableName tags ≠ ___a64_stack ∧
    Arm64CiliumCallerTables.tableName tags ≠ ___a64_stack_tag := by decide +kernel
private theorem cell_names : ∀ tags (i : Fin 31),
    Arm64CiliumCallerInitializers.name tags i ≠ ___a64_stack ∧
    Arm64CiliumCallerInitializers.name tags i ≠ ___a64_stack_tag := by decide +kernel
private theorem scalar_names : ∀ i : Fin 2,
    Arm64CiliumCallerEntryScalars.name i ≠ ___a64_stack ∧
    Arm64CiliumCallerEntryScalars.name i ≠ ___a64_stack_tag := by decide +kernel

section FirstStores
variable {m before : CC.Mem} {header : Storage m} {value original : BitVec 64}
variable (word : Arm64CiliumCallerMOVSTPWriterWord20.Store (before := before) header value)
variable (tags : Arm64CiliumCallerMOVSTPWriterTag20.Store (before := word.after) header original)

/-- Compose frames from the exact first word16 store and its tagbyte2 RMW.
Only the two allocated destination blocks are excluded. -/
theorem bound_frame {id : CC.Ident} {ty : CC.Ty} {block : CC.Block}
    (binding : (allocation m).1.get id = some (block,ty))
    (notWord : id ≠ ___a64_stack) (notTag : id ≠ ___a64_stack_tag)
    (chunk : CC.Chunk) (offset : Int) :
    CC.Mem.load chunk tags.after block offset = CC.Mem.load chunk before block offset :=
  (Arm64CiliumCallerMOVSTPWriterTag20.bound_frame tags binding notTag chunk offset).trans
    (Arm64CiliumCallerMOVSTPWriterWord20.bound_frame word binding notWord chunk offset)

theorem table_frame (kind : Bool) (table : Table kind m) (chunk : CC.Chunk) (offset : Int) :
    CC.Mem.load chunk tags.after table.block offset = CC.Mem.load chunk before table.block offset :=
  bound_frame word tags table.binding (table_names kind).1 (table_names kind).2 chunk offset

theorem cell_frame (kind : Bool) (cells : Cells kind m) (i : Fin 31)
    (chunk : CC.Chunk) (offset : Int) :
    CC.Mem.load chunk tags.after (cells.block i) offset = CC.Mem.load chunk before (cells.block i) offset :=
  bound_frame word tags (cells.binding i) (cell_names kind i).1 (cell_names kind i).2 chunk offset

theorem scalar_frame (scalars : Arm64CiliumCallerEntryScalars.Locals m) (i : Fin 2)
    (chunk : CC.Chunk) (offset : Int) :
    CC.Mem.load chunk tags.after (scalars.block i) offset = CC.Mem.load chunk before (scalars.block i) offset :=
  bound_frame word tags (scalars.binding i) (scalar_names i).1 (scalar_names i).2 chunk offset

theorem abi_frame (chunk : CC.Chunk) (offset : Int) :
    CC.Mem.load chunk tags.after (header.block 6) offset = CC.Mem.load chunk before (header.block 6) offset :=
  bound_frame word tags (header.binding 6) (by decide +kernel) (by decide +kernel) chunk offset

/-- Store access frames transfer the selected right without identifying the
current access map with the initial allocation's map. -/
theorem selected_access (chunk : CC.Chunk) (block : CC.Block) (offset : Int) :
    CC.Mem.validAccess tags.after chunk block offset .Writable =
      CC.Mem.validAccess before chunk block offset .Writable := by
  have same : tags.after.access = before.access := tags.access.trans word.access
  exact CC.Mem.validAccess_congr (fun _ => by simp only [CC.Mem.perm,same])

theorem second_rights
    (wordRight : CC.Mem.validAccess before .Mint64 (header.block 0) 24 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint64 (header.block 2) 0 .Writable = true) :
    CC.Mem.validAccess tags.after .Mint64 (header.block 0) 24 .Writable = true ∧
    CC.Mem.validAccess tags.after .Mint64 (header.block 2) 0 .Writable = true :=
  ⟨(selected_access word tags .Mint64 (header.block 0) 24).trans wordRight,
    (selected_access word tags .Mint64 (header.block 2) 0).trans tagRight⟩

/-- These are exactly the table pointers and cell contents read by the
original GPR19 reader, materializer and source-tag reread. -/
theorem reader19_inputs (wordsTable : Table false m) (tagsTable : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m) (v19 : BitVec 64) (t19 : BitVec 8)
    (wordSlot : CC.Mem.load .Mint64 before wordsTable.block 152 = some (.Vptr (wordCells.block 19) 0))
    (tagSlot : CC.Mem.load .Mint64 before tagsTable.block 152 = some (.Vptr (tagCells.block 19) 0))
    (wordCell : CC.Mem.load .Mint64 before (wordCells.block 19) 0 = some (.Vlong v19))
    (tagCell : CC.Mem.load .Mint8unsigned before (tagCells.block 19) 0 = some (.Vint (t19.setWidth 32))) :
    CC.Mem.load .Mint64 tags.after wordsTable.block 152 = some (.Vptr (wordCells.block 19) 0) ∧
    CC.Mem.load .Mint64 tags.after tagsTable.block 152 = some (.Vptr (tagCells.block 19) 0) ∧
    CC.Mem.load .Mint64 tags.after (wordCells.block 19) 0 = some (.Vlong v19) ∧
    CC.Mem.load .Mint8unsigned tags.after (tagCells.block 19) 0 = some (.Vint (t19.setWidth 32)) :=
  ⟨(table_frame word tags false wordsTable .Mint64 152).trans wordSlot,
    (table_frame word tags true tagsTable .Mint64 152).trans tagSlot,
    (cell_frame word tags false wordCells 19 .Mint64 0).trans wordCell,
    (cell_frame word tags true tagCells 19 .Mint8unsigned 0).trans tagCell⟩

theorem sp_abi_inputs (scalars : Arm64CiliumCallerEntryScalars.Locals m) (delta : BitVec 64)
    (sp : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong delta))
    (abi : CC.Mem.load .Mint8unsigned before (header.block 6) 0 = some (.Vint (1#32))) :
    CC.Mem.load .Mint64 tags.after (scalars.block 0) 0 = some (.Vlong delta) ∧
    CC.Mem.load .Mint8unsigned tags.after (header.block 6) 0 = some (.Vint (1#32)) :=
  ⟨(scalar_frame word tags scalars 0 .Mint64 0).trans sp,
    (abi_frame word tags .Mint8unsigned 0).trans abi⟩

theorem word_reads :
    CC.Mem.load .Mint64 tags.after (header.block 0) 16 = some (.Vlong value) ∧
    CC.Mem.load .Mint64 tags.after (header.block 0) 0 = CC.Mem.load .Mint64 before (header.block 0) 0 ∧
    CC.Mem.load .Mint64 tags.after (header.block 0) 24 = CC.Mem.load .Mint64 before (header.block 0) 24 := by
  have first := Arm64CiliumCallerMOVSTPWriterTag20.word_values word tags
  refine ⟨first.1,first.2,?_⟩
  exact (Arm64CiliumCallerMOVSTPWriterTag20.bound_frame tags (header.binding 0)
    (by decide +kernel) .Mint64 24).trans
      (Arm64CiliumCallerMOVSTPWriterWord20.disjoint_frame word .Mint64 24 (.inr (by decide +kernel)))

/-- The second RMW receives the first RMW's actual readback, not the old tag
word. The intervening word24 store is the exact second store. -/
theorem second_tag_read (v19 : BitVec 64)
    (second : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := tags.after) header v19) :
    CC.Mem.load .Mint64 second.after (header.block 2) 0 =
      some (.Vlong (Arm64CiliumCallerMOVSTPWriterTag20.updated original)) :=
  Arm64CiliumCallerMOVSTPWriterTag19.current_read second tags.read

end FirstStores

theorem byte2_zero (original : BitVec 64) :
    (Arm64CiliumCallerMOVSTPWriterTag20.updated original &&& ((255#64) <<< 16)) = (0#64) := by
  rw [Arm64CiliumCallerMOVSTPWriterTag20.updated_eq,BitVec.and_assoc]
  change original &&& (0#64) = (0#64)
  exact BitVec.and_zero

theorem byte3_zero (original : BitVec 64) :
    (Arm64CiliumCallerMOVSTPWriterTag19.updated original &&& ((255#64) <<< 24)) = (0#64) := by
  rw [Arm64CiliumCallerMOVSTPWriterTag19.updated_eq,BitVec.and_assoc]
  change original &&& (0#64) = (0#64)
  exact BitVec.and_zero

/-- Both cleared bytes are derived from the two actual masked updates. -/
theorem second_tag_bytes {m before : CC.Mem} {header : Storage m} (original : BitVec 64)
    (result : Arm64CiliumCallerMOVSTPWriterTag19.Store (before := before) header
      (Arm64CiliumCallerMOVSTPWriterTag20.updated original)) :
    CC.Mem.load .Mint64 result.after (header.block 2) 0 =
      some (.Vlong (Arm64CiliumCallerMOVSTPWriterTag19.updated
        (Arm64CiliumCallerMOVSTPWriterTag20.updated original))) ∧
    (Arm64CiliumCallerMOVSTPWriterTag19.updated (Arm64CiliumCallerMOVSTPWriterTag20.updated original)
      &&& ((255#64) <<< 16)) = (0#64) ∧
    (Arm64CiliumCallerMOVSTPWriterTag19.updated (Arm64CiliumCallerMOVSTPWriterTag20.updated original)
      &&& ((255#64) <<< 24)) = (0#64) :=
  ⟨result.read,
    (Arm64CiliumCallerMOVSTPWriterTag19.previous_byte2 _).trans (byte2_zero original),
    byte3_zero _⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPFirstStoreFrame
