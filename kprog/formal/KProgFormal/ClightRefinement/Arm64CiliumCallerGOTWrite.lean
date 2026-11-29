import KProgFormal.ClightRefinement.Arm64CiliumCallerGOTSource
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVWrite

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerGOTWrite
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerMOVADRPSource (symbolBlock)
open Arm64CiliumCallerGOTSource (resultEnv)

/-- Exactly the actual X8 pointer and tag6 writes made by this invocation. -/
structure Stores {m : CC.Mem} (before : CC.Mem) (words : Cells false m) (tags : Cells true m) where
  middle : CC.Mem
  after : CC.Mem
  word : CC.Mem.store .Mint64 before (words.block 8) 0 (.Vptr symbolBlock 0) = some middle
  tag : CC.Mem.store .Mint8unsigned middle (tags.block 8) 0 (.Vint (6#32)) = some after

variable {m before : CC.Mem} {words : Cells false m} {tags : Cells true m}

theorem stores (wordRight : CC.Mem.validAccess before .Mint64 (words.block 8) 0 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint8unsigned (tags.block 8) 0 .Writable = true) :
    Nonempty (Stores before words tags) := by
  obtain ⟨middle,word⟩ : ∃ middle,CC.Mem.store .Mint64 before (words.block 8) 0
      (.Vptr symbolBlock 0) = some middle := by
    simp only [CC.Mem.store,wordRight,ite_true]
    exact ⟨_,rfl⟩
  have writable : CC.Mem.validAccess middle .Mint8unsigned (tags.block 8) 0 .Writable = true := by
    exact (CC.Mem.validAccess_store_eq word .Mint8unsigned (tags.block 8) 0 .Writable).trans tagRight
  obtain ⟨after,tag⟩ : ∃ after,CC.Mem.store .Mint8unsigned middle (tags.block 8) 0
      (.Vint (6#32)) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  exact ⟨⟨middle,after,word,tag⟩⟩

theorem access (effect : Stores before words tags) : effect.after.access = before.access :=
  (CC.Mem.store_access effect.tag).trans (CC.Mem.store_access effect.word)
theorem frontier (effect : Stores before words tags) : effect.after.nextblock = before.nextblock :=
  (CC.Mem.store_nextblock effect.tag).trans (CC.Mem.store_nextblock effect.word)

theorem bound_frame (effect : Stores before words tags) {id : CC.Ident} {ty : CC.Ty} {b : CC.Block}
    (binding : (allocation m).1.get id = some (b,ty))
    (notWord : id ≠ Arm64CiliumCallerInitializers.name false 8)
    (notTag : id ≠ Arm64CiliumCallerInitializers.name true 8) (c : CC.Chunk) (o : Int) :
    CC.Mem.load c effect.after b o = CC.Mem.load c before b o := by
  have separate := (Arm64CiliumCallerMOVAllocation.storage m).2
  have wordOther := separate _ _ _ _ binding (words.binding 8) notWord
  have tagOther := separate _ _ _ _ binding (tags.binding 8) notTag
  exact (CC.Mem.load_store_other effect.tag c b o (.inl tagOther)).trans
    (CC.Mem.load_store_other effect.word c b o (.inl wordOther))

/-- The original writer runs from the same loaded header/tables and two stores. -/
theorem helper (effect : Stores before words tags) (entry : Header m)
    (wordTable : Arm64CiliumCallerTables.Table false m)
    (tagTable : Arm64CiliumCallerTables.Table true m) (sp : CC.Block) (oldSP : CC.Val)
    (spPointer : CC.Mem.load .Mint64 before entry.block 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 before sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 before entry.block 0 = some (.Vptr wordTable.block 0))
    (wordSlot : CC.Mem.load .Mint64 before wordTable.block 64 = some (.Vptr (words.block 8) 0))
    (tagRoot : CC.Mem.load .Mint64 before entry.block 8 = some (.Vptr tagTable.block 0))
    (tagSlot : CC.Mem.load .Mint64 before tagTable.block 64 = some (.Vptr (tags.block 8) 0))
    (k : CC.Cont) (valid : CC.isCallCont k = true) :
    InternalRun ge 53
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer)
        [.Vptr entry.block 0,.Vlong (8#64),.Vptr symbolBlock 0,.Vint (6#32)] k before)
      (.Returnstate .Vundef k effect.after) := by
  have separate := (Arm64CiliumCallerMOVAllocation.storage m).2
  have wordHeader := separate _ _ _ _ entry.binding (words.binding 8) (by decide +kernel)
  have wordTableOther := separate _ _ _ _ tagTable.binding (words.binding 8) (by decide +kernel)
  have tagRootAfter : CC.Mem.load .Mint64 effect.middle entry.block 8 = some (.Vptr tagTable.block 0) :=
    (CC.Mem.load_store_other effect.word .Mint64 entry.block 8 (.inl wordHeader)).trans tagRoot
  have tagSlotAfter : CC.Mem.load .Mint64 effect.middle tagTable.block 64 = some (.Vptr (tags.block 8) 0) :=
    (CC.Mem.load_store_other effect.word .Mint64 tagTable.block 64 (.inl wordTableOther)).trans tagSlot
  exact Arm64PointerWrite.execute_value_stores_loaded_layout ge Arm64CiliumCallerMOVWrite.layout
    k valid before effect.middle effect.after entry.block sp wordTable.block (words.block 8)
    tagTable.block (tags.block 8) oldSP 8 (.Vptr symbolBlock 0) (6#8)
    spPointer spRead wordRoot wordSlot tagRootAfter tagSlotAfter (fun _ => rfl) effect.word effect.tag

/-- Return from the actual writer and reach the original byte-load successor. -/
theorem leave (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 2
      (.Returnstate .Vundef (Arm64CiliumCallerGOTSource.writeContinuation (allocation m).1 le k) memory)
      (.State procedure Arm64CiliumCallerGOTSource.rest k (allocation m).1 (resultEnv le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp only [steps,InternalPath,InternalState,CC.doStep,Arm64CiliumCallerGOTSource.writeContinuation,
      CC.setOpttemp,CC.E0,CC.Eapp,List.nil_append] <;> trivial

/-- Both final cell observations come from these actual stores. -/
theorem readback (effect : Stores before words tags) :
    CC.Mem.load .Mint64 effect.after (words.block 8) 0 = some (.Vptr symbolBlock 0) ∧
    CC.Mem.load .Mint8unsigned effect.after (tags.block 8) 0 = some (.Vint (6#32)) := by
  have separate := (Arm64CiliumCallerMOVAllocation.storage m).2
  have different := separate _ _ _ _ (words.binding 8) (tags.binding 8) (by decide +kernel)
  refine ⟨?_,?_⟩
  · exact (CC.Mem.load_store_other effect.tag .Mint64 (words.block 8) 0 (.inl different)).trans
      (CC.Mem.load_store_same effect.word)
  · exact CC.Mem.load_store_same effect.tag

/-- Derive the actual pointer rewrite/tag6 stores and execute original label10. -/
theorem execute {args : List CC.Val} {initial heap : CC.Mem} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial (allocation m).1 temps heap)
    (entry : Header m) (wordTable : Arm64CiliumCallerTables.Table false m)
    (tagTable : Arm64CiliumCallerTables.Table true m) (sp : CC.Block) (oldSP : CC.Val)
    (spPointer : CC.Mem.load .Mint64 before entry.block 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 before sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 before entry.block 0 = some (.Vptr wordTable.block 0))
    (wordSlot : CC.Mem.load .Mint64 before wordTable.block 64 = some (.Vptr (words.block 8) 0))
    (tagRoot : CC.Mem.load .Mint64 before entry.block 8 = some (.Vptr tagTable.block 0))
    (tagSlot : CC.Mem.load .Mint64 before tagTable.block 64 = some (.Vptr (tags.block 8) 0))
    (wordRight : CC.Mem.validAccess before .Mint64 (words.block 8) 0 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint8unsigned (tags.block 8) 0 .Writable = true)
    {labels addresses origins s configAddress gotPage}
    (h : Arm64CiliumCallerMOVADRPPending.Pending labels addresses origins before (.Vptr entry.block 0) s configAddress gotPage)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ effect : Stores before words tags,
      InternalRun ge 90
        (.State procedure Arm64CiliumCallerMOVPendingCaller.rest k (allocation m).1 le before)
        (.State procedure Arm64CiliumCallerGOTSource.rest k (allocation m).1 (resultEnv le) effect.after) := by
  obtain ⟨effect⟩ := stores wordRight tagRight
  have call := Arm64CiliumCallerGOTSource.execute entered entry.block entry.binding h le k
  have run := helper effect entry wordTable tagTable sp oldSP spPointer spRead wordRoot wordSlot tagRoot tagSlot
    (Arm64CiliumCallerGOTSource.writeContinuation (allocation m).1 le k) rfl
  exact ⟨effect,call.trans (run.trans (leave le effect.after k))⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerGOTWrite
