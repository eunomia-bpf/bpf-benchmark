import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVEntryStorePrefix
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVFirstSTRRegisters

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVEntryFirstSTR
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerMOVInitializerPrefix (Resources Rights)
open Arm64CiliumCallerMOVEntryInitializers (Callbacks temps trace)
open Arm64CiliumCallerMOVEntryStorePrefix (resultEnv)
open Arm64CiliumCallerDefaults (Locals)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerSPPreindex (delta)
open Arm64CiliumCallerNativeFirstSTR (after address afterProfile observation)

/-- Derive actual source entry execution and native firstSTR correspondence
from the SAME returned stores and reached inputs. Neither successful source
execution nor final native/source representation is an input. Callback traces
remain separate from the native STR observation. -/
theorem entry {m : CC.Mem} (r : Resources m) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (calls : Callbacks m r.abi ctx ofs) (locals : Locals m)
    (cbRights : ∀ i : Fin 5,CC.Mem.validAccess calls.afterSecond .Mint32 r.abi.block
      (Arm64CiliumCallerCB.offset i) .Writable = true)
    (defaultRights : ∀ i : Fin 9,CC.Mem.validAccess calls.afterSecond
      (Arm64CiliumCallerDefaults.chunk i) (locals.block i) 0 .Writable = true)
    (words : Table false m) (tags : Table true m) (wordCells : Cells false m) (tagCells : Cells true m)
    (lr : Arm64CiliumCallerLink.LRLocal m)
    (inputs : Fin 30 → BitVec 64) (flagInputs : Fin 4 → BitVec 64) (vectorInputs : Fin 64 → BitVec 64)
    (labels : Arm64CodeRegisters.Labels) (addresses : Arm64Registers.PointerOrigins)
    (origins : Reference.Provenance.AArch64.Origins) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (stack : Reference.AArch64.sp s = origins.stack)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (address s) 8 = true)
    (aligned : MemoryMode.spAligned .checked s.machine) (noError : read_err s.machine = .None)
    (origin : BitVec 64) (pc : Reference.AArch64.pc s = origin)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (k : CC.Cont) :
    ∃ beforeGPR,
      CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ofs] k m) (trace calls)
        (.State procedure Arm64CiliumCallerDefaults.after k (allocation m).1 (temps calls) beforeGPR) ∧
      ∀ (afterGPR : CC.Mem) (traceGPR : CC.Trace)
        (gprs : Arm64CiliumCallerMOVGPRSequence.Chain m inputs 0 31 beforeGPR traceGPR afterGPR),
      (∀ i : Fin 31,CC.Mem.validAccess afterGPR .Mint64 words.block (8*(i.val : Int)) .Writable = true) →
      (∀ i : Fin 31,CC.Mem.validAccess afterGPR .Mint64 tags.block (8*(i.val : Int)) .Writable = true) →
      ∃ beforeFlags,
        CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ofs] k m)
          (CC.Eapp (trace calls) traceGPR)
          (.State procedure Arm64CiliumCallerInitializers.afterTables k (allocation m).1
            (Arm64CiliumCallerGPRSequence.finalTemps inputs 0 31 (temps calls)) beforeFlags) ∧
        ∀ (beforeLR : CC.Mem) (traceFlags : CC.Trace)
          (flags : Arm64CiliumCallerMOVFlags.Chain m flagInputs 0 4 beforeFlags traceFlags beforeLR),
        CC.Mem.validAccess beforeLR .Mint64 lr.block 0 .Writable = true →
        ∃ beforeVectors,
          CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ofs] k m)
            (CC.Eapp (CC.Eapp (trace calls) traceGPR) traceFlags)
            (.State procedure Arm64CiliumCallerFlags.vectorStart k (allocation m).1
              (Arm64CiliumCallerFlagSequence.finalTemps flagInputs 0 4
                (Arm64CiliumCallerGPRSequence.finalTemps inputs 0 31 (temps calls))) beforeVectors) ∧
          ∀ (afterVectors : CC.Mem) (traceVectors : CC.Trace)
            (vectors : Arm64CiliumCallerMOVVectorSequence.Chain m r.vectors vectorInputs 0 64
              beforeVectors traceVectors afterVectors),
          Rights r afterVectors →
          ∃ initialized finalLe,∃ spWritten : Arm64CiliumCallerSPWriteMemory.Store
              (before := initialized) r.header r.sources r.scalars,
            CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ofs] k m)
              (CC.Eapp (CC.Eapp (CC.Eapp (trace calls) traceGPR) traceFlags) traceVectors)
              (.State procedure Arm64CiliumCallerMOVR30Word.stage
                (Arm64CiliumCallerMOVStoreSuccessor.continuation k) (allocation m).1
                (resultEnv finalLe) spWritten.after) ∧
            Arm64CiliumCallerVectorPointerLoopSequence.Initialized r.header r.vectors spWritten.after 32 ∧
            Arm64CiliumCallerMOVHeaderTail.Initialized r.header r.tail spWritten.after 16 ∧
            Arm64CiliumCallerHeaderSequence.Initialized r.header r.sources spWritten.after 12 ∧
            CC.Mem.load .Mint64 spWritten.after (r.scalars.block 0) 0 = some (.Vlong delta) ∧
            Arm64EntryMemory.borrowed spWritten.after.nextblock .Mint64 spWritten.after
              (.Vptr r.header.block 0) Arm64Program._sp = some (.Vlong delta) ∧
            FrameBelow m.nextblock afterVectors spWritten.after ∧
            spWritten.after.access = afterVectors.access ∧ spWritten.after.nextblock = afterVectors.nextblock ∧
            ∀ (base original : BitVec 64) (traceOrigin : CC.Trace) (supplied : CC.Mem),
              CC.Mem.load .Mint64 spWritten.after words.block 240 =
                some (.Vptr (wordCells.block ⟨30,by decide⟩) 0) →
              CC.Mem.load .Mint64 spWritten.after (wordCells.block ⟨30,by decide⟩) 0 = some (.Vlong (0#64)) →
              CC.Mem.load .Mint64 spWritten.after tags.block 240 =
                some (.Vptr (tagCells.block ⟨30,by decide⟩) 0) →
              CC.Mem.load .Mint8unsigned spWritten.after (tagCells.block ⟨30,by decide⟩) 0 = some (.Vint (10#32)) →
              CC.Mem.load .Mint8unsigned spWritten.after (locals.block 5) 0 = some (.Vint (0#32)) →
              CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv [.Vint (3#32)]
                spWritten.after traceOrigin (.Vlong base) supplied →
              CC.Mem.validAccess supplied .Mint64 (locals.block 3) 0 .Writable = true →
              CC.Mem.validAccess supplied .Mint8unsigned (locals.block 5) 0 .Writable = true →
              CC.Mem.validAccess supplied .Mint64 (r.tail.block 0) 0 .Writable = true →
              CC.Mem.validAccess supplied .Mint64 (r.tail.block 1) 0 .Writable = true →
              CC.Mem.validAccess supplied .Mint64 (r.tail.block 2) 0 .Writable = true →
              CC.Mem.load .Mint8unsigned supplied (r.tail.block 6) 0 = some (.Vint (1#32)) →
              CC.Mem.load .Mint64 supplied (r.scalars.block 0) 0 = some (.Vlong delta) →
              CC.Mem.load .Mint64 supplied tags.block 240 = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0) →
              CC.Mem.load .Mint8unsigned supplied (tagCells.block ⟨30,by decide⟩) 0 = some (.Vint (10#32)) →
              CC.Mem.load .Mint64 supplied (r.tail.block 2) 0 = some (.Vlong original) →
              Arm64CiliumCallerHeaderSequence.Initialized r.header r.sources supplied 12 →
              (∀ i : Fin 31,CC.Mem.load .Mint64 supplied words.block (8*(i.val : Int)) =
                some (.Vptr (wordCells.block i) 0)) →
              (∀ i : Fin 31,CC.Mem.load .Mint64 supplied tags.block (8*(i.val : Int)) =
                some (.Vptr (tagCells.block i) 0)) →
              Arm64CiliumCallerVectorPointerLoopSequence.Initialized r.header r.vectors supplied 32 →
              (∀ i : Fin 31,∃ value raw kind,
                Arm64EntryMemory.gpr supplied.nextblock supplied (.Vptr r.header.block 0) i.val =
                  some (value,.Vint (kind.setWidth 32)) ∧
                Arm64Registers.ValueRep addresses value raw ∧
                Arm64CodeRegisters.Coordinate labels origins s raw kind (Reference.AArch64.gpr s i)) →
              (∀ i : Fin 32,Arm64EntryMemory.vector supplied.nextblock supplied (.Vptr r.header.block 0) i =
                some (.Vlong ((Reference.AArch64.readVector s i).setWidth 64),
                  .Vlong (((Reference.AArch64.readVector s i) >>> 64).setWidth 64))) →
              Arm64Nop.FlagsRepresent supplied.nextblock supplied (.Vptr r.header.block 0) s →
              Arm64EntryMemory.borrowed supplied.nextblock .Mint64 supplied (.Vptr r.header.block 0)
                Arm64Program._sp = some (.Vlong delta) →
              base = Reference.AArch64.gpr s 30 →
              Arm64CiliumCallerNativeMemory.Region supplied
                (Arm64CiliumCallerNativeSTRBytes.view s.machine profile) (r.tail.block 0) 0 (address s) 32 →
              ∃ cache : Arm64CiliumCallerReturnMemory.Store (supplied := supplied) locals base,
                ∃ word : Arm64CiliumCallerMemoryWriterWord.Store (before := cache.after) r.tail base,
                  ∃ payload : Arm64CiliumCallerMemoryWriterPayload.Store (before := word.after) r.tail,
                    ∃ tag : Arm64CiliumCallerMemoryWriterTag.Store (before := payload.after) r.tail original,
                      CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ofs] k m)
                        (CC.Eapp (CC.Eapp (CC.Eapp (CC.Eapp (trace calls) traceGPR) traceFlags)
                          traceVectors) traceOrigin)
                        (.State procedure Arm64CiliumCallerWidthPrefix.rest k (allocation m).1
                          (Arm64CiliumCallerMOVStoreReturnSuffix.resultEnv r.tail wordCells tagCells
                            (resultEnv finalLe) base original) tag.after) ∧
                      CC.Mem.load .Mint64 tag.after (r.tail.block 0) 0 = some (.Vlong base) ∧
                      CC.Mem.load .Mint64 tag.after (r.tail.block 1) 0 = some (.Vlong (0#64)) ∧
                      CC.Mem.load .Mint64 tag.after (r.tail.block 2) 0 =
                        some (.Vlong (Arm64CiliumCallerMOVMemoryWriterTag.updated original)) ∧
                      CC.Mem.load .Mint64 tag.after (r.scalars.block 0) 0 = some (.Vlong delta) ∧
                      Reference.AArch64.step s = ⟨after s profile,[observation s],none⟩ ∧
                      Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
                        tag.after.nextblock tag.after (.Vptr r.header.block 0) (after s profile) ∧
                      Arm64CiliumCallerNativeMemory.Region tag.after
                        (Arm64CiliumCallerNativeSTRBytes.view (after s profile).machine (afterProfile s profile))
                        (r.tail.block 0) 0 (address s) 32 := by
  obtain ⟨beforeGPR,firstRun,nextGPR⟩ := Arm64CiliumCallerMOVEntryStorePrefix.entry
    r ctx ofs calls locals cbRights defaultRights words tags wordCells tagCells lr inputs flagInputs vectorInputs k
  refine ⟨beforeGPR,firstRun,?_⟩
  intro afterGPR traceGPR gprs wordRights tagRights
  obtain ⟨beforeFlags,toFlags,nextFlags⟩ := nextGPR afterGPR traceGPR gprs wordRights tagRights
  refine ⟨beforeFlags,toFlags,?_⟩
  intro beforeLR traceFlags flags lrRight
  obtain ⟨beforeVectors,toVectors,nextVectors⟩ := nextFlags beforeLR traceFlags flags lrRight
  refine ⟨beforeVectors,toVectors,?_⟩
  intro afterVectors traceVectors vectors rights
  obtain ⟨initialized,finalLe,spWritten,actualEntry,ptrs,tail,header,sp,borrowed,frame,access,frontier,nextOrigin⟩ :=
    nextVectors afterVectors traceVectors vectors rights
  refine ⟨initialized,finalLe,spWritten,actualEntry,ptrs,tail,header,sp,borrowed,frame,access,frontier,?_⟩
  intro base original traceOrigin supplied wordSlot wordRead tagSlot tagRead validZero provider
    baseRight validRight wordRight payloadRight tagRight abi spRead slot tagValue tagword
    currentHeader currentWords currentTags currentPointers currentGPR currentVectors currentFlags currentSP
    binding prior
  obtain ⟨cache,word,payload,tag,run,dataRead,payloadRead,tagsRead,spFinal⟩ :=
    nextOrigin base original traceOrigin supplied wordSlot wordRead tagSlot tagRead validZero provider
      baseRight validRight wordRight payloadRight tagRight abi spRead slot tagValue tagword
  let stores : Arm64CiliumCallerMOVStoreFrames.Stores (supplied := supplied) locals r.tail base original :=
    ⟨cache,word,payload,tag⟩
  obtain ⟨native,represented,region⟩ := Arm64CiliumCallerMOVFirstSTRRegisters.paired stores r.header r.sources
    words tags wordCells tagCells currentHeader currentWords currentTags r.vectors currentPointers
    labels addresses origins s profile stack currentGPR currentVectors currentFlags currentSP binding prior
    profileRead writable aligned noError origin pc code
  exact ⟨cache,word,payload,tag,run,dataRead,payloadRead,tagsRead,spFinal,native,represented,region⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVEntryFirstSTR
