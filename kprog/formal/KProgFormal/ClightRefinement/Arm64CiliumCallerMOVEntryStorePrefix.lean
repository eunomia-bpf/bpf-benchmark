import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVEntryInitializers
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemOffset
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVStoreReturnSuffix

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVEntryStorePrefix
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerMOVInitializerPrefix (Resources Rights)
open Arm64CiliumCallerMOVEntryInitializers (Callbacks temps trace)
open Arm64CiliumCallerDefaults (Locals)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerSPPreindex (delta)

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  Arm64CiliumCallerMemOffset.resultEnv (Arm64CiliumCallerMOVSPInitializer.resultEnv le)

/-- Width8 and offset0 are actual path assignments, not supplied poststate values. -/
theorem values (le : CC.TempEnv) :
    (resultEnv le).get ___a64_l_width = some (.Vint (8#32)) ∧
    (resultEnv le).get ___a64_store_off = some (.Vlong (0#64)) := by
  constructor
  · unfold resultEnv
    rw [Arm64CiliumCallerMemOffset.temp_frame _ ___a64_l_width
      (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)]
    rw [Arm64CiliumCallerMemOffsetPrefix.temp_frame _ ___a64_l_width
      (by decide +kernel) (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel) (by decide +kernel)]
    simpa +decide only [Arm64CiliumCallerMOVSPInitializer.resultEnv,
      Arm64CiliumCallerSPPreindex.resultEnv,CC.PTree.gso] using
      Arm64CiliumCallerMOVFirstSTRGuards.result_width le
  · exact Arm64CiliumCallerMOVMemOffset.offset_zero (Arm64CiliumCallerMOVSPInitializer.resultEnv le)

/-- Original source/continuation data identities, without old-world execution. -/
theorem source_stages (k : CC.Cont) :
    Arm64CiliumCallerMemOffsetPrefix.rest = Arm64CiliumCallerMOVR30Word.stage ∧
    Arm64CiliumCallerStoreSuccessor.continuation k = Arm64CiliumCallerMOVStoreSuccessor.continuation k :=
  ⟨rfl,rfl⟩

/-- The SAME64 callbacks feed the single683 initializer suffix, actual59
preindex steps/44writer steps, and77offset steps. Keep the reached heap's
current tail globals/header/pointers and actual SP-store witness throughout. -/
theorem after_vectors {m before afterVectors : CC.Mem} (r : Resources m)
    {inputs : Fin 64 → BitVec 64} {traceVectors : CC.Trace}
    (vectors : Arm64CiliumCallerMOVVectorSequence.Chain m r.vectors inputs 0 64 before traceVectors afterVectors)
    (rights : Rights r afterVectors) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (le : CC.TempEnv) (k : CC.Cont) (input : le.get _ctx = some (.Vptr ctx ofs)) :
    ∃ initialized finalLe,∃ written : Arm64CiliumCallerSPWriteMemory.Store
        (before := initialized) r.header r.sources r.scalars,
      CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerFlags.vectorStart k (allocation m).1 le before) traceVectors
        (.State procedure Arm64CiliumCallerMOVR30Word.stage
          (Arm64CiliumCallerMOVStoreSuccessor.continuation k) (allocation m).1 (resultEnv finalLe) written.after) ∧
      (resultEnv finalLe).get ___a64_l_width = some (.Vint (8#32)) ∧
      (resultEnv finalLe).get ___a64_store_off = some (.Vlong (0#64)) ∧
      Arm64CiliumCallerVectorPointerLoopSequence.Initialized r.header r.vectors written.after 32 ∧
      Arm64CiliumCallerMOVHeaderTail.Initialized r.header r.tail written.after 16 ∧
      Arm64CiliumCallerHeaderSequence.Initialized r.header r.sources written.after 12 ∧
      CC.Mem.load .Mint64 written.after (r.scalars.block 0) 0 = some (.Vlong delta) ∧
      Arm64EntryMemory.borrowed written.after.nextblock .Mint64 written.after (.Vptr r.header.block 0)
        Arm64Program._sp = some (.Vlong delta) ∧
      FrameBelow m.nextblock afterVectors written.after ∧ written.after.access = afterVectors.access ∧
      written.after.nextblock = afterVectors.nextblock := by
  have carried : (Arm64CiliumCallerVectorSequence.finalTemps inputs 0 64 le).get _ctx = some (.Vptr ctx ofs) :=
    (Arm64CiliumCallerHelperSetup.vector_temps inputs 0 64 le).trans input
  obtain ⟨initialized,finalLe,written,run,index,context,ptrs,tail,header,sp,xdp,borrowed,frame,access,frontier⟩ :=
    Arm64CiliumCallerMOVSPInitializer.execute r rights ctx ofs
      (Arm64CiliumCallerVectorSequence.finalTemps inputs 0 64 le) k carried
  have offset := Arm64CiliumCallerMOVMemOffset.execute (allocation m).1
    (Arm64CiliumCallerMOVSPInitializer.resultEnv finalLe) written.after k
  have suffix := run.trans offset
  rw [(source_stages k).1,(source_stages k).2] at suffix
  refine ⟨initialized,finalLe,written,?_,(values finalLe).1,(values finalLe).2,
    ptrs,tail,header,sp,borrowed,frame,access,frontier⟩
  simpa only [resultEnv,CC.Eapp,CC.E0,List.append_nil] using
    star_trans (Arm64CiliumCallerMOVVectorSequence.whole vectors le k) suffix.sound

/-- Full actual current entry to first STR and its real origin-return writer.
Every callback chain starts on its actual preceding heap. The only later
conditions are actual reached observations/outcome and selected write rights;
no successful source run or final representation is an input. -/
theorem entry {m : CC.Mem} (r : Resources m) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (calls : Callbacks m r.abi ctx ofs) (locals : Locals m)
    (cbRights : ∀ i : Fin 5,CC.Mem.validAccess calls.afterSecond .Mint32 r.abi.block
      (Arm64CiliumCallerCB.offset i) .Writable = true)
    (defaultRights : ∀ i : Fin 9,CC.Mem.validAccess calls.afterSecond
      (Arm64CiliumCallerDefaults.chunk i) (locals.block i) 0 .Writable = true)
    (words : Table false m) (tags : Table true m) (wordCells : Cells false m) (tagCells : Cells true m)
    (lr : Arm64CiliumCallerLink.LRLocal m)
    (inputs : Fin 30 → BitVec 64) (flagInputs : Fin 4 → BitVec 64) (vectorInputs : Fin 64 → BitVec 64)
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
                      CC.Mem.load .Mint64 tag.after (r.scalars.block 0) 0 = some (.Vlong delta) := by
  obtain ⟨beforeGPR,firstRun,nextGPR⟩ := Arm64CiliumCallerMOVEntryInitializers.entry
    r ctx ofs calls locals cbRights defaultRights words tags wordCells tagCells lr inputs flagInputs vectorInputs k
  refine ⟨beforeGPR,firstRun,?_⟩
  intro afterGPR traceGPR gprs wordRights tagRights
  obtain ⟨beforeFlags,toFlags,nextFlags⟩ := nextGPR afterGPR traceGPR gprs wordRights tagRights
  refine ⟨beforeFlags,toFlags,?_⟩
  intro beforeLR traceFlags flags lrRight
  obtain ⟨beforeVectors,toVectors,_⟩ := nextFlags beforeLR traceFlags flags lrRight
  refine ⟨beforeVectors,toVectors,?_⟩
  intro afterVectors traceVectors vectors rights
  have input : (Arm64CiliumCallerFlagSequence.finalTemps flagInputs 0 4
      (Arm64CiliumCallerGPRSequence.finalTemps inputs 0 31 (temps calls))).get _ctx = some (.Vptr ctx ofs) := by
    rw [Arm64CiliumCallerHelperSetup.flag_temps,Arm64CiliumCallerHelperSetup.gpr_temps]
    exact Arm64CiliumCallerMOVEntryInitializers.context_temp calls
  obtain ⟨initialized,finalLe,spWritten,vectorRun,width,zero,ptrs,tail,header,sp,borrowed,frame,access,frontier⟩ :=
    after_vectors r vectors rights ctx ofs _ k input
  have actualEntry := star_trans toVectors vectorRun
  refine ⟨initialized,finalLe,spWritten,actualEntry,ptrs,tail,header,sp,borrowed,frame,access,frontier,?_⟩
  intro base original traceOrigin supplied wordSlot wordRead tagSlot tagRead validZero provider
    baseRight validRight wordRight payloadRight tagRight abi spRead slot tagValue tagword
  obtain ⟨cache,word,payload,tag,run,dataRead,payloadRead,tagsRead,spFinal⟩ :=
    Arm64CiliumCallerMOVStoreReturnSuffix.execute words tags wordCells tagCells locals r.tail r.scalars
      wordSlot wordRead tagSlot tagRead validZero base original traceOrigin provider
      baseRight validRight wordRight payloadRight tagRight abi spRead slot tagValue tagword
      (resultEnv finalLe) width zero k
  exact ⟨cache,word,payload,tag,star_trans actualEntry run,dataRead,payloadRead,tagsRead,spFinal⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVEntryStorePrefix
