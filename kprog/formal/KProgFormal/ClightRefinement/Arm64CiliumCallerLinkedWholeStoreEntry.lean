import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedReaderEntry
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStoreResources

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedWholeStoreEntry
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerEntryScalars (Locals)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerSPPreindex (delta)

/-- One actual linked entry derives the reader heap and resources; the SAME
actual width/store continuation composes into one trace from its initial call.
Provider effects and all successful final stores remain explicit. -/
theorem entry (m : CC.Mem) (abi : Arm64CiliumCallerContext.ABI m)
    (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (results : Bool → CC.Block) (resultOffsets : Bool → CC.Integers.Ptrofs)
    (contextInputs : Arm64CiliumCallerLinkedContextPrefix.Inputs abi ctx ctxOfs results resultOffsets)
    (inputs : Fin 30 → BitVec 64) (outcomes : Arm64CiliumCallerLinkedGPRSequence.Outcomes m inputs)
    (flagInputs : Fin 4 → BitVec 64)
    (flagOutcomes : Arm64CiliumCallerLinkedFlagSequence.Outcomes m flagInputs)
    (vectors : Arm64CiliumCallerVectorSource.Storage m) (vectorInputs : Fin 64 → BitVec 64)
    (vectorOutcomes : Arm64CiliumCallerLinkedVectorSequence.Outcomes vectors vectorInputs) (k : CC.Cont) :
    ∃ storage : Storage m, ∃ header : Header m, ∃ sources : Sources m, ∃ scalars : Locals m,
      ∃ words : Table false m, ∃ tags : Table true m,
        ∃ wordCells : Cells false m, ∃ tagCells : Cells true m,
          ∃ locals : Arm64CiliumCallerDefaults.Locals m,
            ∃ initialTrace before le,
              CC.Star (CC.Step2 ge)
                (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m)
                initialTrace (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after
                  k (allocation m).1 le before) ∧
              Arm64CiliumCallerReaderEntry.Reads before header.block ctx ctxOfs inputs flagInputs vectorInputs ∧
              FrameBelow m.nextblock m before ∧
              (∃ spResult : Arm64CiliumCallerSPWriteMemory.Store (before := before) header sources scalars,
      Arm64EntryMemory.borrowed spResult.after.nextblock .Mint64 spResult.after (.Vptr header.block 0)
        Arm64Program._sp = some (.Vlong delta) ∧
      ∀ (base original : BitVec 64) (trace : CC.Trace) (supplied : CC.Mem),
        CC.externalCall Arm64OriginCache.inputEF (CC.Genv.toSenv ge.genv_genv)
          [.Vint (3#32)] spResult.after trace (.Vlong base) supplied →
        supplied.access = (allocation m).2.access →
        CC.Mem.load .Mint64 supplied (scalars.block 0) 0 = some (.Vlong delta) →
        CC.Mem.load .Mint8unsigned supplied (storage.block 6) 0 = some (.Vint (1#32)) →
        CC.Mem.load .Mint64 supplied tags.block 240 = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0) →
        CC.Mem.load .Mint8unsigned supplied (tagCells.block ⟨30,by decide⟩) 0 = some (.Vint (10#32)) →
        CC.Mem.load .Mint64 supplied (storage.block 2) 0 = some (.Vlong original) →
        ∃ cache : Arm64CiliumCallerReturnMemory.Store (supplied := supplied) locals base,
          ∃ word : Arm64CiliumCallerMemoryWriterWord.Store (before := cache.after) storage base,
            ∃ payload : Arm64CiliumCallerMemoryWriterPayload.Store (before := word.after) storage,
              ∃ tag : Arm64CiliumCallerMemoryWriterTag.Store (before := payload.after) storage original,
                CC.Star (CC.Step2 ge)
                  (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m)
                  (CC.Eapp initialTrace trace) (.State procedure Arm64CiliumCallerWidthPrefix.rest k (allocation m).1
                    (Arm64CiliumCallerPostindex.resultEnv (Arm64CiliumCallerMemoryWriterTail.resultEnv
                      (Arm64CiliumCallerMemoryWriterTail.incomingEnv storage wordCells tagCells (Arm64CiliumCallerLinkedWidthEntry.resultEnv le) base original)))
                    tag.after) ∧
                CC.Mem.load .Mint64 tag.after (storage.block 0) 0 = some (.Vlong base) ∧
                CC.Mem.load .Mint64 tag.after (storage.block 1) 0 = some (.Vlong (0#64)) ∧
                CC.Mem.load .Mint64 tag.after (storage.block 2) 0 =
                  some (.Vlong (Arm64CiliumCallerMemoryWriterTag.updated original)) ∧
                CC.Mem.load .Mint64 tag.after (scalars.block 0) 0 = some (.Vlong delta)) := by
  obtain ⟨storage,header,sources,updates,resource,helper,scalars,stackTags,lr,words,tags,
      wordCells,tagCells,locals,traceFirst,traceSecond,traceGPR,traceFlags,traceVectors,before,le,
      originalRun,finalIndex,temps,vectorPointers,tailReads,headerReads,baseRead,helperRead,
      scalarReads,stackReads,vectorReads,lrRead,flags,gprs,wordReads,tagReads,wordEntry,tagEntry,
      dataRead,endRead,cbReads,defaultReads,observations,frame,access,next⟩ :=
    Arm64CiliumCallerLinkedReaderEntry.entry m abi ctx ctxOfs results resultOffsets contextInputs
      inputs outcomes flagInputs flagOutcomes vectors vectorInputs vectorOutcomes k
  have zero : CC.Mem.load .Mint8unsigned before (locals.block 5) 0 = some (.Vint (0#32)) :=
    defaultReads 5
  obtain ⟨spResult,spRead,returned⟩ := Arm64CiliumCallerLinkedWidthEntry.outcomes
    header sources storage scalars words tags wordCells tagCells ctx ctxOfs inputs wordReads tagReads
    gprs access headerReads scalarReads locals zero le k
  refine ⟨storage,header,sources,scalars,words,tags,wordCells,tagCells,locals,
    CC.Eapp (CC.Eapp (CC.Eapp (CC.Eapp traceFirst traceSecond) traceGPR) traceFlags) traceVectors,
    before,le,originalRun,observations,frame,spResult,spRead,?_⟩
  intro base original trace supplied provider suppliedAccess suppliedSP suppliedABI slot suppliedTag tagword
  obtain ⟨cache,word,payload,tag,run,dataRead,payloadRead,tagRead,spFinal⟩ :=
    returned base original trace supplied provider suppliedAccess suppliedSP suppliedABI slot suppliedTag tagword
  exact ⟨cache,word,payload,tag,star_trans originalRun run,dataRead,payloadRead,tagRead,spFinal⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedWholeStoreEntry
