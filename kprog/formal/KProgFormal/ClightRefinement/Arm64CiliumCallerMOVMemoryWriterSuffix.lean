import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVStoreTag
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterSP
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVStoreSuccessor

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterSuffix
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerDefaults (Locals)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerSPPreindex (delta)

/-- Transfer only a selected permission through the actual stores' access frame. -/
theorem selected_access {before after : CC.Mem} (same : after.access = before.access)
    (chunk : CC.Chunk) (block : CC.Block) (offset : Int) :
    CC.Mem.validAccess after chunk block offset .Writable =
      CC.Mem.validAccess before chunk block offset .Writable :=
  CC.Mem.validAccess_congr (fun _ => by simp only [CC.Mem.perm,same])

noncomputable def sourceEnv {m : CC.Mem} (tagCells : Cells true m) (le : CC.TempEnv) : CC.TempEnv :=
  Arm64CiliumCallerMOVMemoryWriterSP.resultEnv
    (Arm64CiliumCallerMOVMemoryWriterGuard.resultEnv
      (Arm64CiliumCallerMOVMemoryWriterPrefix.resultEnv
        (Arm64CiliumCallerMOVStoreTag.resultEnv tagCells le))) delta
noncomputable def addressEnv {m : CC.Mem} (tagCells : Cells true m) (le : CC.TempEnv)
    (base : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVMemoryWriterAddress.resultEnv (sourceEnv tagCells le) delta base
noncomputable def payloadEnv {m : CC.Mem} (tagCells : Cells true m) (le : CC.TempEnv)
    (base : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVMemoryWriterUnmaterialize.resultEnv
    (Arm64CiliumCallerMOVMemoryWriterMask.resultEnv (addressEnv tagCells le base) base) base
noncomputable def resultEnv {m : CC.Mem} (storage : Storage m) (tagCells : Cells true m)
    (le : CC.TempEnv) (base original : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVStoreSuccessor.resultEnv
    (Arm64CiliumCallerMOVMemoryWriterTail.resultEnv
      (Arm64CiliumCallerMOVMemoryWriterTail.incomingEnv storage (payloadEnv tagCells le base) original))

/-- The actual source setup preserves incoming width/value and derives SP,
offset0 and RETURN tag10 from its real original assignments. -/
theorem source_values {m : CC.Mem} (tagCells : Cells true m) (le : CC.TempEnv) (base : BitVec 64)
    (width : le.get ___a64_l_width = some (.Vint (8#32)))
    (value : le.get ___a64_store_value = some (.Vlong base)) :
    (sourceEnv tagCells le).get ___a64_mwr_base = some (.Vlong delta) ∧
    (sourceEnv tagCells le).get ___a64_mwr_off = some (.Vlong (0#64)) ∧
    (sourceEnv tagCells le).get ___a64_l_width = some (.Vint (8#32)) ∧
    (sourceEnv tagCells le).get ___a64_store_value = some (.Vlong base) ∧
    (sourceEnv tagCells le).get ___a64_store_tag = some (.Vint (10#32)) := by
  refine ⟨?_,?_,?_,?_,?_⟩
  · unfold sourceEnv
    exact (Arm64CiliumCallerMOVMemoryWriterSP.values _ delta).2.2
  · simp +decide only [sourceEnv,Arm64CiliumCallerMOVMemoryWriterSP.resultEnv,
      Arm64CiliumCallerMOVMemoryWriterGuard.resultEnv,Arm64CiliumCallerMOVMemoryWriterPrefix.resultEnv,
      CC.PTree.gso,CC.PTree.gss]
  · simpa +decide only [sourceEnv,Arm64CiliumCallerMOVMemoryWriterSP.resultEnv,
      Arm64CiliumCallerMOVMemoryWriterGuard.resultEnv,Arm64CiliumCallerMOVMemoryWriterPrefix.resultEnv,
      Arm64CiliumCallerMOVStoreTag.resultEnv,CC.PTree.gso] using width
  · simpa +decide only [sourceEnv,Arm64CiliumCallerMOVMemoryWriterSP.resultEnv,
      Arm64CiliumCallerMOVMemoryWriterGuard.resultEnv,Arm64CiliumCallerMOVMemoryWriterPrefix.resultEnv,
      Arm64CiliumCallerMOVStoreTag.resultEnv,CC.PTree.gso] using value
  · simp +decide only [sourceEnv,Arm64CiliumCallerMOVMemoryWriterSP.resultEnv,
      Arm64CiliumCallerMOVMemoryWriterGuard.resultEnv,Arm64CiliumCallerMOVMemoryWriterPrefix.resultEnv,
      Arm64CiliumCallerMOVStoreTag.resultEnv,CC.PTree.gso,CC.PTree.gss]

/-- All payload-loop temporaries are actual preceding path outputs. -/
theorem payload_values {m : CC.Mem} (tagCells : Cells true m) (le : CC.TempEnv) (base : BitVec 64) :
    (payloadEnv tagCells le base).get ___a64_stw_index = some (.Vlong (0#64)) ∧
    (payloadEnv tagCells le base).get ___a64_stw_payload = some (.Vlong (0#64)) ∧
    (payloadEnv tagCells le base).get ___a64_store_tag = some (.Vint (10#32)) ∧
    (payloadEnv tagCells le base).get ___a64_loss_off = some (.Vlong delta) := by
  refine ⟨?_,?_,?_,?_⟩
  · unfold payloadEnv
    rw [Arm64CiliumCallerMOVMemoryWriterUnmaterialize.temp_frame _ base ___a64_stw_index
      (by decide +kernel) (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel) (by decide +kernel)]
    rw [Arm64CiliumCallerMOVMemoryWriterMask.temp_frame _ base ___a64_stw_index
      (by decide +kernel) (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel)]
    exact Arm64CiliumCallerMOVMemoryWriterAddress.index_zero (sourceEnv tagCells le) base
  · exact (Arm64CiliumCallerMOVMemoryWriterUnmaterialize.values
      (Arm64CiliumCallerMOVMemoryWriterMask.resultEnv (addressEnv tagCells le base) base) base).1
  · unfold payloadEnv
    rw [Arm64CiliumCallerMOVMemoryWriterUnmaterialize.temp_frame _ base ___a64_store_tag
      (by decide +kernel) (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel) (by decide +kernel)]
    rw [Arm64CiliumCallerMOVMemoryWriterMask.temp_frame _ base ___a64_store_tag
      (by decide +kernel) (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel)]
    unfold addressEnv
    rw [Arm64CiliumCallerMOVMemoryWriterAddress.temp_frame _ delta base ___a64_store_tag
      (by decide +kernel) (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel)]
    simp +decide only [sourceEnv,Arm64CiliumCallerMOVMemoryWriterSP.resultEnv,
      Arm64CiliumCallerMOVMemoryWriterGuard.resultEnv,Arm64CiliumCallerMOVMemoryWriterPrefix.resultEnv,
      Arm64CiliumCallerMOVStoreTag.resultEnv,CC.PTree.gso,CC.PTree.gss]
  · unfold payloadEnv
    rw [Arm64CiliumCallerMOVMemoryWriterUnmaterialize.temp_frame _ base ___a64_loss_off
      (by decide +kernel) (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel) (by decide +kernel)]
    rw [Arm64CiliumCallerMOVMemoryWriterMask.temp_frame _ base ___a64_loss_off
      (by decide +kernel) (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel)]
    exact (Arm64CiliumCallerMOVMemoryWriterAddress.values _ delta base).1

/-- Original group/tag26 + writer source51 + address18 + mask/store/unmat72
compose167 internal steps on the same cache and selected word-store witness. -/
theorem prefix_run {m supplied : CC.Mem} {locals : Locals m} {base : BitVec 64}
    (cache : Arm64CiliumCallerReturnMemory.Store (supplied := supplied) locals base)
    (storage : Storage m) (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (tags : Table true m) (tagCells : Cells true m)
    (abi : CC.Mem.load .Mint8unsigned supplied (storage.block 6) 0 = some (.Vint (1#32)))
    (sp : CC.Mem.load .Mint64 supplied (scalars.block 0) 0 = some (.Vlong delta))
    (slot : CC.Mem.load .Mint64 supplied tags.block 240 = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0))
    (tag : CC.Mem.load .Mint8unsigned supplied (tagCells.block ⟨30,by decide⟩) 0 = some (.Vint (10#32)))
    (writable : CC.Mem.validAccess supplied .Mint64 (storage.block 0) 0 .Writable = true)
    (le : CC.TempEnv) (width : le.get ___a64_l_width = some (.Vint (8#32)))
    (zero : le.get ___a64_store_off = some (.Vlong (0#64)))
    (value : le.get ___a64_store_value = some (.Vlong base)) (k : CC.Cont) :
    ∃ word : Arm64CiliumCallerMemoryWriterWord.Store (before := cache.after) storage base,
      InternalRun ge 167
        (.State procedure .Sskip (Arm64CiliumCallerMOVReturnEntry.groupCont k) (allocation m).1 le cache.after)
        (.State procedure Arm64CiliumCallerMOVMemoryWriterUnmaterialize.after
          (Arm64CiliumCallerMOVMemoryWriterUnmaterialize.continuation
            (Arm64CiliumCallerMOVMemoryWriterAddress.continuation
              (Arm64CiliumCallerMOVMemoryWriterPrefix.continuation k))) (allocation m).1
          (payloadEnv tagCells le base) word.after) := by
  have abiCurrent := (Arm64CiliumCallerMOVReturnCache.bound_frame cache (storage.binding 6)
    (by decide +kernel) (by decide +kernel) .Mint8unsigned 0).trans abi
  have spCurrent := (Arm64CiliumCallerMOVMemoryWriterSP.resources cache scalars).trans sp
  have zeroCurrent : (Arm64CiliumCallerMOVStoreTag.resultEnv tagCells le).get ___a64_store_off =
      some (.Vlong (0#64)) :=
    (Arm64CiliumCallerMOVStoreTag.temp_frame tagCells le ___a64_store_off
      (by decide +kernel) (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel)).trans zero
  have tagRun := Arm64CiliumCallerMOVStoreTag.advance cache tags tagCells slot tag le k
  have sourceRun := Arm64CiliumCallerMOVMemoryWriterSP.from_prefix (allocation m).1
    (Arm64CiliumCallerMOVStoreTag.resultEnv tagCells le) cache.after (storage.block 6) (scalars.block 0) delta
    (storage.binding 6) abiCurrent (scalars.binding 0) spCurrent zeroCurrent k
  obtain ⟨baseRead,offRead,widthRead,valueRead,tagRead⟩ := source_values tagCells le base width value
  have addressRun := Arm64CiliumCallerMOVMemoryWriterAddress.execute (allocation m).1 (sourceEnv tagCells le)
    cache.after delta base baseRead offRead widthRead valueRead
    (Arm64CiliumCallerMOVMemoryWriterPrefix.continuation k)
  have rights : CC.Mem.validAccess cache.after .Mint64 (storage.block 0) 0 .Writable = true :=
    (selected_access cache.access .Mint64 (storage.block 0) 0).trans writable
  have addressTag : (addressEnv tagCells le base).get ___a64_store_tag = some (.Vint (10#32)) :=
    (Arm64CiliumCallerMOVMemoryWriterAddress.temp_frame (sourceEnv tagCells le) delta base ___a64_store_tag
      (by decide +kernel) (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel)).trans tagRead
  have reached := Arm64CiliumCallerMOVMemoryWriterAddress.values (sourceEnv tagCells le) delta base
  obtain ⟨word,unmat⟩ := Arm64CiliumCallerMOVMemoryWriterUnmaterialize.from_mask cache storage rights
    (addressEnv tagCells le base) reached.2.2.1
    (Arm64CiliumCallerMOVMemoryWriterAddress.index_zero (sourceEnv tagCells le) base)
    reached.2.2.2 addressTag
    (Arm64CiliumCallerMOVMemoryWriterAddress.continuation
      (Arm64CiliumCallerMOVMemoryWriterPrefix.continuation k))
  refine ⟨word,?_⟩
  simpa only [sourceEnv,addressEnv,payloadEnv] using tagRun.trans (sourceRun.trans (addressRun.trans unmat))

/-- Consume only actual supplied reads and three selected write rights. Every
source transition uses the same cache/word/payload/tag stores through the actual
following instruction statement; callbacks are not assumed to preserve memory. -/
theorem resume {m supplied : CC.Mem} {locals : Locals m} {base original : BitVec 64}
    (cache : Arm64CiliumCallerReturnMemory.Store (supplied := supplied) locals base)
    (storage : Storage m) (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (tags : Table true m) (tagCells : Cells true m)
    (abi : CC.Mem.load .Mint8unsigned supplied (storage.block 6) 0 = some (.Vint (1#32)))
    (sp : CC.Mem.load .Mint64 supplied (scalars.block 0) 0 = some (.Vlong delta))
    (slot : CC.Mem.load .Mint64 supplied tags.block 240 = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0))
    (tag : CC.Mem.load .Mint8unsigned supplied (tagCells.block ⟨30,by decide⟩) 0 = some (.Vint (10#32)))
    (tagword : CC.Mem.load .Mint64 supplied (storage.block 2) 0 = some (.Vlong original))
    (wordWritable : CC.Mem.validAccess supplied .Mint64 (storage.block 0) 0 .Writable = true)
    (payloadWritable : CC.Mem.validAccess supplied .Mint64 (storage.block 1) 0 .Writable = true)
    (tagWritable : CC.Mem.validAccess supplied .Mint64 (storage.block 2) 0 .Writable = true)
    (le : CC.TempEnv) (width : le.get ___a64_l_width = some (.Vint (8#32)))
    (zero : le.get ___a64_store_off = some (.Vlong (0#64)))
    (value : le.get ___a64_store_value = some (.Vlong base)) (k : CC.Cont) :
    ∃ word : Arm64CiliumCallerMemoryWriterWord.Store (before := cache.after) storage base,
      ∃ payload : Arm64CiliumCallerMemoryWriterPayload.Store (before := word.after) storage,
        ∃ tagsWritten : Arm64CiliumCallerMemoryWriterTag.Store (before := payload.after) storage original,
          CC.Star (CC.Step2 ge)
            (.State procedure .Sskip (Arm64CiliumCallerMOVReturnEntry.groupCont
              (Arm64CiliumCallerMOVStoreSuccessor.continuation k)) (allocation m).1 le cache.after)
            CC.E0 (.State procedure Arm64CiliumCallerWidthPrefix.rest k (allocation m).1
              (resultEnv storage tagCells le base original) tagsWritten.after) ∧
          CC.Mem.load .Mint64 tagsWritten.after (storage.block 0) 0 = some (.Vlong base) ∧
          CC.Mem.load .Mint64 tagsWritten.after (storage.block 1) 0 = some (.Vlong (0#64)) ∧
          CC.Mem.load .Mint64 tagsWritten.after (storage.block 2) 0 =
            some (.Vlong (Arm64CiliumCallerMOVMemoryWriterTag.updated original)) ∧
          CC.Mem.load .Mint64 tagsWritten.after (scalars.block 0) 0 = some (.Vlong delta) := by
  obtain ⟨word,prefixRun⟩ := prefix_run cache storage scalars tags tagCells abi sp slot tag wordWritable
    le width zero value (Arm64CiliumCallerMOVStoreSuccessor.continuation k)
  have access := word.access.trans cache.access
  have payloadRight : CC.Mem.validAccess word.after .Mint64 (storage.block 1) 0 .Writable = true :=
    (selected_access access .Mint64 (storage.block 1) 0).trans payloadWritable
  have tagRight : CC.Mem.validAccess word.after .Mint64 (storage.block 2) 0 .Writable = true :=
    (selected_access access .Mint64 (storage.block 2) 0).trans tagWritable
  have tagCurrent : CC.Mem.load .Mint64 word.after (storage.block 2) 0 = some (.Vlong original) :=
    (Arm64CiliumCallerMOVMemoryWriterWord.bound_frame word (storage.binding 2) (by decide +kernel) .Mint64 0).trans
      ((Arm64CiliumCallerMOVReturnCache.bound_frame cache (storage.binding 2)
        (by decide +kernel) (by decide +kernel) .Mint64 0).trans tagword)
  have spCurrent : CC.Mem.load .Mint64 word.after (scalars.block 0) 0 = some (.Vlong delta) :=
    (Arm64CiliumCallerMOVMemoryWriterWord.bound_frame word (scalars.binding 0) (by decide +kernel) .Mint64 0).trans
      ((Arm64CiliumCallerMOVMemoryWriterSP.resources cache scalars).trans sp)
  obtain ⟨indexValue,payloadValue,tagValue,offsetValue⟩ := payload_values tagCells le base
  obtain ⟨payload,tagsWritten,writer⟩ := Arm64CiliumCallerMOVMemoryWriterTail.advance storage scalars
    (payloadEnv tagCells le base) original payloadRight tagRight indexValue payloadValue tagValue offsetValue
    tagCurrent spCurrent (Arm64CiliumCallerMOVStoreSuccessor.continuation k)
  have finish := Arm64CiliumCallerMOVStoreSuccessor.finish (allocation m).1
    (Arm64CiliumCallerMOVMemoryWriterTail.resultEnv
      (Arm64CiliumCallerMOVMemoryWriterTail.incomingEnv storage (payloadEnv tagCells le base) original))
    tagsWritten.after k
  have dataValues := Arm64CiliumCallerMOVMemoryWriterTagLoop.data_values word payload tagsWritten
  refine ⟨word,payload,tagsWritten,?_,dataValues.1,dataValues.2,tagsWritten.read,?_⟩
  · simpa only [resultEnv,CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
      star_trans prefixRun.sound (star_trans writer finish.sound)
  · exact Arm64CiliumCallerMOVMemoryWriterTail.sp_read cache storage scalars word payload tagsWritten sp

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterSuffix
