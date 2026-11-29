import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackReturnOutcomes

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMemoryWriterSuffix
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerSPPreindex (delta)

noncomputable def resultEnv {m : CC.Mem} (storage : Storage m)
    (wordCells : Arm64CiliumCallerInitializers.Cells false m)
    (tagCells : Arm64CiliumCallerInitializers.Cells true m)
    (le : CC.TempEnv) (base original : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerPostindex.resultEnv (Arm64CiliumCallerMemoryWriterTail.resultEnv
    (Arm64CiliumCallerMemoryWriterTail.incomingEnv storage wordCells tagCells
      (Arm64CiliumCallerLinkedWidthEntry.resultEnv le) base original))

/-- Consume the SAME returned cache and current supplied-heap observations.
The original word, payload, tag and postindex statements execute in the linked
world; width8 derives from the actual helper result, not a new width premise. -/
theorem resume {m supplied : CC.Mem} {locals : Arm64CiliumCallerDefaults.Locals m}
    {base original : BitVec 64}
    (cache : Arm64CiliumCallerReturnMemory.Store (supplied := supplied) locals base)
    (storage : Storage m) (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (tags : Arm64CiliumCallerTables.Table true m)
    (wordCells : Arm64CiliumCallerInitializers.Cells false m)
    (tagCells : Arm64CiliumCallerInitializers.Cells true m)
    (access : supplied.access = (allocation m).2.access)
    (sp : CC.Mem.load .Mint64 supplied (scalars.block 0) 0 = some (.Vlong delta))
    (abi : CC.Mem.load .Mint8unsigned supplied (storage.block 6) 0 = some (.Vint (1#32)))
    (slot : CC.Mem.load .Mint64 supplied tags.block 240 = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0))
    (tag : CC.Mem.load .Mint8unsigned supplied (tagCells.block ⟨30,by decide⟩) 0 = some (.Vint (10#32)))
    (tagword : CC.Mem.load .Mint64 supplied (storage.block 2) 0 = some (.Vlong original))
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ word : Arm64CiliumCallerMemoryWriterWord.Store (before := cache.after) storage base,
      ∃ payload : Arm64CiliumCallerMemoryWriterPayload.Store (before := word.after) storage,
        ∃ tagsWritten : Arm64CiliumCallerMemoryWriterTag.Store (before := payload.after) storage original,
          CC.Star (CC.Step2 ge)
            (.State procedure .Sskip (Arm64CiliumCallerLinkedReturnSuffix.groupCont k)
              (allocation m).1 (Arm64CiliumCallerLinkedReturnOutcomes.resultEnv wordCells tagCells
                (Arm64CiliumCallerLinkedEntrySPPrefix.resultEnv le) base) cache.after)
            CC.E0 (.State procedure Arm64CiliumCallerWidthPrefix.rest k (allocation m).1
              (resultEnv storage wordCells tagCells le base original) tagsWritten.after) ∧
          CC.Mem.load .Mint64 tagsWritten.after (storage.block 0) 0 = some (.Vlong base) ∧
          CC.Mem.load .Mint64 tagsWritten.after (storage.block 1) 0 = some (.Vlong (0#64)) ∧
          CC.Mem.load .Mint64 tagsWritten.after (storage.block 2) 0 =
            some (.Vlong (Arm64CiliumCallerMemoryWriterTag.updated original)) ∧
          CC.Mem.load .Mint64 tagsWritten.after (scalars.block 0) 0 = some (.Vlong delta) := by
  obtain ⟨word,payload,tagsWritten,writer⟩ := Arm64CiliumCallerMemoryWriterTail.advance
    cache storage scalars tags wordCells tagCells access sp abi slot tag tagword
    (Arm64CiliumCallerLinkedWidthEntry.resultEnv le) (Arm64CiliumCallerLinkedWidthEntry.width_value le)
    (Arm64CiliumCallerStoreSuccessor.continuation k)
  have finish := Arm64CiliumCallerStoreSuccessor.finish (allocation m).1
    (Arm64CiliumCallerMemoryWriterTail.resultEnv
      (Arm64CiliumCallerMemoryWriterTail.incomingEnv storage wordCells tagCells
        (Arm64CiliumCallerLinkedWidthEntry.resultEnv le) base original)) tagsWritten.after k
  have values := Arm64CiliumCallerMemoryWriterTagLoop.data_values word payload tagsWritten
  refine ⟨word,payload,tagsWritten,?_,values.1,values.2,tagsWritten.read,?_⟩
  · simpa only [CC.Eapp,CC.E0,List.append_nil,resultEnv,
      Arm64CiliumCallerReturnOutcomes.groupCont,Arm64CiliumCallerLinkedReturnSuffix.groupCont,
      Arm64CiliumCallerReturnOutcomes.reachedEnv,Arm64CiliumCallerLinkedReturnOutcomes.resultEnv,
      Arm64CiliumCallerLinkedReturnOutcomes.incomingEnv,Arm64CiliumCallerLinkedEntrySPPrefix.resultEnv]
      using star_trans writer finish.sound
  · exact Arm64CiliumCallerMemoryWriterTail.sp_read cache storage scalars word payload tagsWritten sp

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMemoryWriterSuffix
