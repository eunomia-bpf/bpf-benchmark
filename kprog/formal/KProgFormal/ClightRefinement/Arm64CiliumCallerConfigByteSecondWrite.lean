import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondWriterCall
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteWriter
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVWrite

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondWrite
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerConfigByteSecondWriterCall (resultEnv)

/-- Exactly the actual W10 scalar and tag0 writes made by this invocation. -/
structure Stores {m : CC.Mem} (before : CC.Mem) (words : Cells false m) (tags : Cells true m) (byte : BitVec 8) where
  middle : CC.Mem
  after : CC.Mem
  word : CC.Mem.store .Mint64 before (words.block 10) 0 (.Vlong (byte.setWidth 64)) = some middle
  tag : CC.Mem.store .Mint8unsigned middle (tags.block 10) 0 (.Vint (0#32)) = some after

variable {m before : CC.Mem} {words : Cells false m} {tags : Cells true m} {byte : BitVec 8}

theorem stores (wordRight : CC.Mem.validAccess before .Mint64 (words.block 10) 0 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint8unsigned (tags.block 10) 0 .Writable = true) :
    Nonempty (Stores before words tags byte) := by
  obtain ⟨middle,word⟩ : ∃ middle,CC.Mem.store .Mint64 before (words.block 10) 0
      (.Vlong (byte.setWidth 64)) = some middle := by
    simp only [CC.Mem.store,wordRight,ite_true]
    exact ⟨_,rfl⟩
  have writable : CC.Mem.validAccess middle .Mint8unsigned (tags.block 10) 0 .Writable = true := by
    exact (CC.Mem.validAccess_store_eq word .Mint8unsigned (tags.block 10) 0 .Writable).trans tagRight
  obtain ⟨after,tag⟩ : ∃ after,CC.Mem.store .Mint8unsigned middle (tags.block 10) 0
      (.Vint (0#32)) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  exact ⟨⟨middle,after,word,tag⟩⟩

theorem access (effect : Stores before words tags byte) : effect.after.access = before.access :=
  (CC.Mem.store_access effect.tag).trans (CC.Mem.store_access effect.word)
theorem frontier (effect : Stores before words tags byte) : effect.after.nextblock = before.nextblock :=
  (CC.Mem.store_nextblock effect.tag).trans (CC.Mem.store_nextblock effect.word)

theorem bound_frame (effect : Stores before words tags byte) {id : CC.Ident} {ty : CC.Ty} {b : CC.Block}
    (binding : (allocation m).1.get id = some (b,ty))
    (notWord : id ≠ Arm64CiliumCallerInitializers.name false 10)
    (notTag : id ≠ Arm64CiliumCallerInitializers.name true 10) (c : CC.Chunk) (o : Int) :
    CC.Mem.load c effect.after b o = CC.Mem.load c before b o := by
  have separate := (Arm64CiliumCallerMOVAllocation.storage m).2
  have wordOther := separate _ _ _ _ binding (words.binding 10) notWord
  have tagOther := separate _ _ _ _ binding (tags.binding 10) notTag
  exact (CC.Mem.load_store_other effect.tag c b o (.inl tagOther)).trans
    (CC.Mem.load_store_other effect.word c b o (.inl wordOther))

/-- The original writer runs from the same loaded header/tables and two stores. -/
theorem helper (effect : Stores before words tags byte) (entry : Header m)
    (wordTable : Arm64CiliumCallerTables.Table false m)
    (tagTable : Arm64CiliumCallerTables.Table true m) (sp : CC.Block) (oldSP : CC.Val)
    (spPointer : CC.Mem.load .Mint64 before entry.block 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 before sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 before entry.block 0 = some (.Vptr wordTable.block 0))
    (wordSlot : CC.Mem.load .Mint64 before wordTable.block 80 = some (.Vptr (words.block 10) 0))
    (tagRoot : CC.Mem.load .Mint64 before entry.block 8 = some (.Vptr tagTable.block 0))
    (tagSlot : CC.Mem.load .Mint64 before tagTable.block 80 = some (.Vptr (tags.block 10) 0))
    (k : CC.Cont) (valid : CC.isCallCont k = true) :
    InternalRun ge 59
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write)
        [.Vptr entry.block 0,.Vlong (10#64),.Vlong (byte.setWidth 64),.Vint (1#32)] k before)
      (.Returnstate .Vundef k effect.after) := by
  have separate := (Arm64CiliumCallerMOVAllocation.storage m).2
  have wordHeader := separate _ _ _ _ entry.binding (words.binding 10) (by decide +kernel)
  have wordTableOther := separate _ _ _ _ tagTable.binding (words.binding 10) (by decide +kernel)
  have tagRootAfter : CC.Mem.load .Mint64 effect.middle entry.block 8 = some (.Vptr tagTable.block 0) :=
    (CC.Mem.load_store_other effect.word .Mint64 entry.block 8 (.inl wordHeader)).trans tagRoot
  have tagSlotAfter : CC.Mem.load .Mint64 effect.middle tagTable.block 80 = some (.Vptr (tags.block 10) 0) :=
    (CC.Mem.load_store_other effect.word .Mint64 tagTable.block 80 (.inl wordTableOther)).trans tagSlot
  exact Arm64CiliumCallerConfigByteWriter.execute ge Arm64CiliumCallerConfigByteWriter.layout
    k valid before effect.middle effect.after entry.block sp wordTable.block (words.block 10)
    tagTable.block (tags.block 10) oldSP (10 : Fin 31) byte
    spPointer spRead wordRoot wordSlot tagRootAfter tagSlotAfter effect.word effect.tag

/-- Return through the original non-result call continuation. -/
theorem leave (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 2
      (.Returnstate .Vundef (Arm64CiliumCallerConfigByteSecondWriterCall.continuation e le k) memory)
      (.State procedure Arm64CiliumCallerConfigByteSecondWriterCall.post (Arm64CiliumCallerConfigByteSecondWriterCall.tail k) e (resultEnv le) memory) := by
  apply internalRun_of_steps
  all_goals simp only [steps,InternalPath,InternalState,CC.doStep,
    Arm64CiliumCallerConfigByteSecondWriterCall.continuation,CC.setOpttemp,CC.E0,CC.Eapp,List.nil_append] <;> trivial

/-- Both final cell observations come from these actual stores. -/
theorem readback (effect : Stores before words tags byte) :
    CC.Mem.load .Mint64 effect.after (words.block 10) 0 = some (.Vlong (byte.setWidth 64)) ∧
    CC.Mem.load .Mint8unsigned effect.after (tags.block 10) 0 = some (.Vint (0#32)) := by
  have separate := (Arm64CiliumCallerMOVAllocation.storage m).2
  have different := separate _ _ _ _ (words.binding 10) (tags.binding 10) (by decide +kernel)
  refine ⟨?_,?_⟩
  · exact (CC.Mem.load_store_other effect.tag .Mint64 (words.block 10) 0 (.inl different)).trans
      (CC.Mem.load_store_same effect.word)
  · exact CC.Mem.load_store_same effect.tag

/-- Construct the actual selected stores from current write access and execute
original preserve selection, scalar helper and return on those SAME heaps. -/
theorem execute {args : List CC.Val} {initial heap : CC.Mem} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial (allocation m).1 temps heap)
    (entry : Header m) (wordTable : Arm64CiliumCallerTables.Table false m)
    (tagTable : Arm64CiliumCallerTables.Table true m) (sp : CC.Block) (oldSP : CC.Val)
    (spPointer : CC.Mem.load .Mint64 before entry.block 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 before sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 before entry.block 0 = some (.Vptr wordTable.block 0))
    (wordSlot : CC.Mem.load .Mint64 before wordTable.block 80 = some (.Vptr (words.block 10) 0))
    (tagRoot : CC.Mem.load .Mint64 before entry.block 8 = some (.Vptr tagTable.block 0))
    (tagSlot : CC.Mem.load .Mint64 before tagTable.block 80 = some (.Vptr (tags.block 10) 0))
    (wordRight : CC.Mem.validAccess before .Mint64 (words.block 10) 0 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint8unsigned (tags.block 10) 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont)
    (tag : le.get Arm64CiliumCallerUnit.___a64_load_tag__1 = some (.Vint (0#32)))
    (width : le.get Arm64CiliumCallerUnit.___a64_l_width__5 = some (.Vint (1#32)))
    (loaded : le.get Arm64CiliumCallerUnit.___a64_load_value__1 = some (.Vlong (byte.setWidth 64))) :
    ∃ effect : Stores before words tags byte,
      InternalRun ge 105
        (.State procedure Arm64CiliumCallerConfigByteSecondTagPrefix.writer (Arm64CiliumCallerConfigByteSecondWriterCall.startContinuation k) (allocation m).1 le before)
        (.State procedure Arm64CiliumCallerConfigByteSecondWriterCall.post (Arm64CiliumCallerConfigByteSecondWriterCall.tail k) (allocation m).1 (resultEnv le) effect.after) := by
  obtain ⟨effect⟩ := stores wordRight tagRight
  have call := Arm64CiliumCallerConfigByteSecondWriterCall.execute entered entry.block entry.binding le before k byte tag width loaded
  have run := helper effect entry wordTable tagTable sp oldSP spPointer spRead wordRoot wordSlot tagRoot tagSlot
    (Arm64CiliumCallerConfigByteSecondWriterCall.continuation (allocation m).1 le k) rfl
  exact ⟨effect,call.trans (run.trans (leave (allocation m).1 le effect.after k))⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondWrite
