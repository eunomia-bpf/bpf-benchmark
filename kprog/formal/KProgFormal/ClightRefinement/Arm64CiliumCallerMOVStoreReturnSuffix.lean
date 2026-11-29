import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterSuffix

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVStoreReturnSuffix
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerDefaults (Locals)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerSPPreindex (delta)

/-- Carry the actual pre-reader width8/off0 through current readers,
materialization and cache-return temps. No new reached-value oracle is supplied. -/
theorem incoming_values {m : CC.Mem} (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) (base : BitVec 64)
    (width : le.get ___a64_l_width = some (.Vint (8#32)))
    (zero : le.get ___a64_store_off = some (.Vlong (0#64))) :
    (Arm64CiliumCallerMOVReturnEntry.resultEnv wordCells tagCells le base).get ___a64_l_width =
      some (.Vint (8#32)) ∧
    (Arm64CiliumCallerMOVReturnEntry.resultEnv wordCells tagCells le base).get ___a64_store_off =
      some (.Vlong (0#64)) := by
  constructor
  · simpa +decide only [Arm64CiliumCallerMOVReturnEntry.resultEnv,
      Arm64CiliumCallerMOVReturnEntry.reachedEnv,Arm64CiliumCallerMOVReturnCache.resultEnv,
      Arm64CiliumCallerMOVReturnCache.valueEnv,Arm64CiliumCallerMOVReturnCache.baseEnv,
      Arm64CiliumCallerMOVReturnCache.cacheEnv,Arm64CiliumCallerMOVReturnProvider.resultEnv,
      Arm64CiliumCallerMOVR30Tag.resultEnv,Arm64CiliumCallerMOVR30Word.resultEnv,CC.PTree.gso] using width
  · simpa +decide only [Arm64CiliumCallerMOVReturnEntry.resultEnv,
      Arm64CiliumCallerMOVReturnEntry.reachedEnv,Arm64CiliumCallerMOVReturnCache.resultEnv,
      Arm64CiliumCallerMOVReturnCache.valueEnv,Arm64CiliumCallerMOVReturnCache.baseEnv,
      Arm64CiliumCallerMOVReturnCache.cacheEnv,Arm64CiliumCallerMOVReturnProvider.resultEnv,
      Arm64CiliumCallerMOVR30Tag.resultEnv,Arm64CiliumCallerMOVR30Word.resultEnv,CC.PTree.gso] using zero

noncomputable def resultEnv {m : CC.Mem} (storage : Storage m)
    (wordCells : Cells false m) (tagCells : Cells true m) (le : CC.TempEnv)
    (base original : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVMemoryWriterSuffix.resultEnv storage tagCells
    (Arm64CiliumCallerMOVReturnEntry.resultEnv wordCells tagCells le base) base original

/-- Execute actual current readers/call, consume the real kind3 outcome and
its SAME supplied heap/cache, then execute the actual full writer suffix.
Only selected write rights and reached pre/post-callback reads are consumed. -/
theorem execute {m memory supplied : CC.Mem}
    (words : Table false m) (tags : Table true m) (wordCells : Cells false m) (tagCells : Cells true m)
    (locals : Locals m) (storage : Storage m) (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (wordSlot : CC.Mem.load .Mint64 memory words.block 240 = some (.Vptr (wordCells.block ⟨30,by decide⟩) 0))
    (wordRead : CC.Mem.load .Mint64 memory (wordCells.block ⟨30,by decide⟩) 0 = some (.Vlong (0#64)))
    (tagSlot : CC.Mem.load .Mint64 memory tags.block 240 = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0))
    (tagRead : CC.Mem.load .Mint8unsigned memory (tagCells.block ⟨30,by decide⟩) 0 = some (.Vint (10#32)))
    (validZero : CC.Mem.load .Mint8unsigned memory (locals.block 5) 0 = some (.Vint (0#32)))
    (base original : BitVec 64) (trace : CC.Trace)
    (provider : CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv
      [.Vint (3#32)] memory trace (.Vlong base) supplied)
    (baseWritable : CC.Mem.validAccess supplied .Mint64 (locals.block 3) 0 .Writable = true)
    (validWritable : CC.Mem.validAccess supplied .Mint8unsigned (locals.block 5) 0 .Writable = true)
    (wordWritable : CC.Mem.validAccess supplied .Mint64 (storage.block 0) 0 .Writable = true)
    (payloadWritable : CC.Mem.validAccess supplied .Mint64 (storage.block 1) 0 .Writable = true)
    (tagWritable : CC.Mem.validAccess supplied .Mint64 (storage.block 2) 0 .Writable = true)
    (abi : CC.Mem.load .Mint8unsigned supplied (storage.block 6) 0 = some (.Vint (1#32)))
    (sp : CC.Mem.load .Mint64 supplied (scalars.block 0) 0 = some (.Vlong delta))
    (slot : CC.Mem.load .Mint64 supplied tags.block 240 = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0))
    (tag : CC.Mem.load .Mint8unsigned supplied (tagCells.block ⟨30,by decide⟩) 0 = some (.Vint (10#32)))
    (tagword : CC.Mem.load .Mint64 supplied (storage.block 2) 0 = some (.Vlong original))
    (le : CC.TempEnv) (width : le.get ___a64_l_width = some (.Vint (8#32)))
    (zero : le.get ___a64_store_off = some (.Vlong (0#64))) (k : CC.Cont) :
    ∃ cache : Arm64CiliumCallerReturnMemory.Store (supplied := supplied) locals base,
      ∃ word : Arm64CiliumCallerMemoryWriterWord.Store (before := cache.after) storage base,
        ∃ payload : Arm64CiliumCallerMemoryWriterPayload.Store (before := word.after) storage,
          ∃ tagsWritten : Arm64CiliumCallerMemoryWriterTag.Store (before := payload.after) storage original,
            CC.Star (CC.Step2 ge)
              (.State procedure Arm64CiliumCallerMOVR30Word.stage
                (Arm64CiliumCallerMOVStoreSuccessor.continuation k) (allocation m).1 le memory)
              trace (.State procedure Arm64CiliumCallerWidthPrefix.rest k (allocation m).1
                (resultEnv storage wordCells tagCells le base original) tagsWritten.after) ∧
            CC.Mem.load .Mint64 tagsWritten.after (storage.block 0) 0 = some (.Vlong base) ∧
            CC.Mem.load .Mint64 tagsWritten.after (storage.block 1) 0 = some (.Vlong (0#64)) ∧
            CC.Mem.load .Mint64 tagsWritten.after (storage.block 2) 0 =
              some (.Vlong (Arm64CiliumCallerMOVMemoryWriterTag.updated original)) ∧
            CC.Mem.load .Mint64 tagsWritten.after (scalars.block 0) 0 = some (.Vlong delta) := by
  obtain ⟨cache,returned,value⟩ := Arm64CiliumCallerMOVReturnEntry.outcomes words tags wordCells tagCells
    locals wordSlot wordRead tagSlot tagRead validZero base trace provider baseWritable validWritable
    le (Arm64CiliumCallerMOVStoreSuccessor.continuation k)
  obtain ⟨carriedWidth,carriedZero⟩ := incoming_values wordCells tagCells le base width zero
  obtain ⟨word,payload,tagsWritten,written,dataRead,payloadRead,tagsRead,spRead⟩ :=
    Arm64CiliumCallerMOVMemoryWriterSuffix.resume cache storage scalars tags tagCells abi sp slot tag tagword
      wordWritable payloadWritable tagWritable
      (Arm64CiliumCallerMOVReturnEntry.resultEnv wordCells tagCells le base)
      carriedWidth carriedZero value k
  refine ⟨cache,word,payload,tagsWritten,?_,dataRead,payloadRead,tagsRead,spRead⟩
  simpa only [resultEnv,CC.Eapp,CC.E0,List.append_nil] using star_trans returned written

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVStoreReturnSuffix
